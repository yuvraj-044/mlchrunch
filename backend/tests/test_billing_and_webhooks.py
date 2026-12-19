import hashlib
import hmac
import json
import time


def test_sandbox_checkout_unlocks_pro(client):
    client.post("/api/v1/auth/register", json={"email": "buyer@example.com", "password": "Password123!", "display_name": "Buyer"})
    assert client.get("/api/v1/lessons/kv-cache-paging-batching-and-scheduling").json()["state"]["kind"] == "locked"

    checkout = client.post("/api/v1/checkout")
    assert checkout.status_code == 200
    session_id = checkout.json()["session_id"]
    assert checkout.json()["provider"] == "sandbox"

    confirm = client.post("/api/v1/checkout/sandbox/confirm", json={"session_id": session_id})
    assert confirm.status_code == 200
    assert confirm.json()["plan"] == "pro"

    # Now gated lesson is unlocked
    unlocked = client.get("/api/v1/lessons/kv-cache-paging-batching-and-scheduling")
    assert unlocked.status_code == 200
    assert unlocked.json()["state"]["kind"] == "ok"

    # Duplicate checkout must reject with 409
    dup = client.post("/api/v1/checkout")
    assert dup.status_code == 409

    orders = client.get("/api/v1/billing/orders").json()
    assert orders["paid"] is True
    assert orders["orders"][0]["status"] == "paid"


def test_stripe_webhook_signature_and_unlock(client):
    reg = client.post("/api/v1/auth/register", json={"email": "hook@example.com", "password": "Password123!", "display_name": "Hook"})
    user_id = reg.json()["account"]["user_id"]

    payload = json.dumps({
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "id": "cs_live_test_999",
                "payment_status": "paid",
                "client_reference_id": user_id,
                "amount_total": 999,
                "currency": "usd",
                "customer": "cus_123",
            }
        },
    }).encode("utf-8")

    # Reject invalid signature
    bad = client.post("/api/v1/webhooks/stripe", content=payload, headers={"Stripe-Signature": "t=1,v1=bad"})
    assert bad.status_code == 400

    ts = str(int(time.time()))
    sig = hmac.new(b"whsec_test_secret_123", f"{ts}.{payload.decode()}".encode(), hashlib.sha256).hexdigest()
    ok = client.post("/api/v1/webhooks/stripe", content=payload, headers={"Stripe-Signature": f"t={ts},v1={sig}"})
    assert ok.status_code == 200

    me = client.get("/api/v1/auth/me").json()
    assert me["paid"] is True
    assert me["plan"] == "pro"
