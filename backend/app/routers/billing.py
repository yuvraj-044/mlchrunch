from datetime import datetime, timezone
import json
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Entitlement, PaymentOrder, User
from ..schemas import CheckoutCreateResponse, SandboxCheckoutConfirmRequest
from ..security import get_current_user
from ..services.payment_service import PaymentService

router = APIRouter(prefix="/api/v1", tags=["billing"])


def _grant_pro_entitlement(
    db: Session,
    user_id: str,
    session_id: str,
    amount_cents: int,
    currency: str,
    customer_id: str | None = None,
) -> None:
    now = datetime.now(timezone.utc)
    ent = db.get(Entitlement, user_id)
    if not ent:
        ent = Entitlement(
            user_id=user_id,
            plan="pro",
            paid=True,
            stripe_customer_id=customer_id,
            stripe_session_id=session_id,
            amount_cents=amount_cents,
            currency=currency,
            purchased_at=now,
        )
        db.add(ent)
    else:
        ent.plan = "pro"
        ent.paid = True
        ent.stripe_customer_id = customer_id or ent.stripe_customer_id
        ent.stripe_session_id = session_id
        ent.amount_cents = amount_cents
        ent.currency = currency
        ent.purchased_at = ent.purchased_at or now

    order = db.query(PaymentOrder).filter(PaymentOrder.external_session_id == session_id).first()
    if order:
        order.status = "paid"
        order.completed_at = now
    db.commit()


@router.post("/checkout", response_model=CheckoutCreateResponse)
def create_checkout(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.entitlement and user.entitlement.paid:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Account already has Lifetime Pro access")

    svc = PaymentService()
    session = svc.create_checkout_session(user.id, user.email)

    db.add(
        PaymentOrder(
            user_id=user.id,
            provider=session["provider"],
            external_session_id=session["session_id"],
            status="pending",
            amount_cents=session["amount_cents"],
            currency=session["currency"],
        )
    )
    db.commit()
    return CheckoutCreateResponse(**session)


@router.post("/checkout/sandbox/confirm")
def confirm_sandbox_checkout(
    payload: SandboxCheckoutConfirmRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = (
        db.query(PaymentOrder)
        .filter(
            PaymentOrder.external_session_id == payload.session_id,
            PaymentOrder.user_id == user.id,
            PaymentOrder.provider == "sandbox",
        )
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sandbox checkout session not found")

    _grant_pro_entitlement(
        db=db,
        user_id=user.id,
        session_id=order.external_session_id,
        amount_cents=order.amount_cents,
        currency=order.currency,
    )
    return {"status": "paid", "plan": "pro", "session_id": order.external_session_id}


@router.post("/webhooks/stripe")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(default="", alias="Stripe-Signature"),
    db: Session = Depends(get_db),
):
    raw_body = await request.body()
    svc = PaymentService()
    if not svc.verify_stripe_signature(raw_body, stripe_signature):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Stripe signature")

    event = json.loads(raw_body.decode("utf-8"))
    if event.get("type") == "checkout.session.completed":
        obj = event["data"]["object"]
        if obj.get("payment_status") == "paid":
            user_id = obj.get("client_reference_id") or (obj.get("metadata") or {}).get("user_id")
            if user_id and db.get(User, user_id):
                _grant_pro_entitlement(
                    db=db,
                    user_id=user_id,
                    session_id=obj["id"],
                    amount_cents=obj.get("amount_total") or 999,
                    currency=obj.get("currency") or "usd",
                    customer_id=obj.get("customer"),
                )
    return {"received": True}


@router.get("/billing/orders")
def list_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    orders = (
        db.query(PaymentOrder)
        .filter(PaymentOrder.user_id == user.id)
        .order_by(PaymentOrder.created_at.desc())
        .all()
    )
    return {
        "plan": "pro" if (user.entitlement and user.entitlement.paid) else "free",
        "paid": bool(user.entitlement and user.entitlement.paid),
        "purchased_at": user.entitlement.purchased_at if user.entitlement else None,
        "orders": [
            {
                "id": o.id,
                "provider": o.provider,
                "external_session_id": o.external_session_id,
                "status": o.status,
                "amount_cents": o.amount_cents,
                "currency": o.currency,
                "created_at": o.created_at,
                "completed_at": o.completed_at,
            }
            for o in orders
        ],
    }
