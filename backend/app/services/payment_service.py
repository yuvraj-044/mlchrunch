import hashlib
import hmac
import time
import uuid
import httpx

from ..config import get_settings


class PaymentService:
    """Stripe Checkout integration with deterministic local sandbox mode when STRIPE_SECRET_KEY is unset."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def create_checkout_session(self, user_id: str, email: str) -> dict:
        if self.settings.stripe_secret_key:
            return self._create_stripe_session(user_id, email)

        session_id = f"cs_sandbox_{uuid.uuid4().hex[:20]}"
        checkout_url = f"{self.settings.frontend_url.rstrip('/')}/checkout/sandbox?session_id={session_id}"
        return {
            "session_id": session_id,
            "checkout_url": checkout_url,
            "provider": "sandbox",
            "amount_cents": self.settings.stripe_price_amount_cents,
            "currency": self.settings.stripe_currency,
        }

    def _create_stripe_session(self, user_id: str, email: str) -> dict:
        url = "https://api.stripe.com/v1/checkout/sessions"
        data = {
            "mode": "payment",
            "success_url": f"{self.settings.frontend_url.rstrip('/')}/settings?checkout=success&session_id={{CHECKOUT_SESSION_ID}}",
            "cancel_url": f"{self.settings.frontend_url.rstrip('/')}/settings?checkout=cancelled",
            "client_reference_id": user_id,
            "customer_email": email,
            "line_items[0][price_data][currency]": self.settings.stripe_currency,
            "line_items[0][price_data][product_data][name]": "ByteML Lifetime Pro Access",
            "line_items[0][price_data][unit_amount]": str(self.settings.stripe_price_amount_cents),
            "line_items[0][quantity]": "1",
            "metadata[user_id]": user_id,
        }
        headers = {"Authorization": f"Bearer {self.settings.stripe_secret_key}"}
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(url, data=data, headers=headers)
            resp.raise_for_status()
            payload = resp.json()
        return {
            "session_id": payload["id"],
            "checkout_url": payload["url"],
            "provider": "stripe",
            "amount_cents": self.settings.stripe_price_amount_cents,
            "currency": self.settings.stripe_currency,
        }

    def verify_stripe_signature(self, raw_body: bytes, sig_header: str) -> bool:
        secret = self.settings.stripe_webhook_secret
        if not secret:
            return False
        parts = dict(item.split("=", 1) for item in sig_header.split(",") if "=" in item)
        timestamp = parts.get("t")
        signature = parts.get("v1")
        if not timestamp or not signature:
            return False
        if abs(time.time() - int(timestamp)) > 300:
            return False
        signed_payload = f"{timestamp}.{raw_body.decode('utf-8')}".encode("utf-8")
        expected = hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)
