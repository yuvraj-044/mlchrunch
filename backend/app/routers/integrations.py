from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..models import IntegrationConfig, User
from ..schemas import IntegrationUpdateRequest
from ..security import get_current_user, get_current_user_optional
from ..services.ai_service import AiService

router = APIRouter(prefix="/api/v1/integrations", tags=["integrations"])


@router.get("")
def list_integrations(
    user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    ai_providers = AiService().provider_catalog()
    user_configs = {}
    if user:
        for cfg in db.query(IntegrationConfig).filter(IntegrationConfig.user_id == user.id).all():
            user_configs[cfg.provider] = {
                "model_name": cfg.model_name,
                "endpoint_url": cfg.endpoint_url,
                "is_enabled": cfg.is_enabled,
                "updated_at": cfg.updated_at,
            }

    for p in ai_providers:
        p["user_config"] = user_configs.get(p["id"])

    platform = [
        {
            "id": "supabase",
            "name": "Supabase (PostgreSQL + Auth + Storage)",
            "configured": bool(settings.supabase_url and settings.supabase_anon_key),
            "mode": "cloud" if settings.supabase_url else "local-sqlite-fallback",
        },
        {
            "id": "stripe",
            "name": "Stripe Checkout & Webhooks",
            "configured": bool(settings.stripe_secret_key),
            "mode": "live/test-stripe" if settings.stripe_secret_key else "local-sandbox",
        },
    ]

    return {"ai_providers": ai_providers, "platform_integrations": platform}


@router.put("")
def upsert_integration(
    payload: IntegrationUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cfg = (
        db.query(IntegrationConfig)
        .filter(IntegrationConfig.user_id == user.id, IntegrationConfig.provider == payload.provider)
        .first()
    )
    if not cfg:
        cfg = IntegrationConfig(
            user_id=user.id,
            provider=payload.provider,
            model_name=payload.model_name.strip(),
            endpoint_url=payload.endpoint_url.strip(),
            is_enabled=payload.is_enabled,
        )
        db.add(cfg)
    else:
        cfg.model_name = payload.model_name.strip()
        cfg.endpoint_url = payload.endpoint_url.strip()
        cfg.is_enabled = payload.is_enabled
    db.commit()
    db.refresh(cfg)
    return {
        "provider": cfg.provider,
        "model_name": cfg.model_name,
        "endpoint_url": cfg.endpoint_url,
        "is_enabled": cfg.is_enabled,
        "updated_at": cfg.updated_at,
    }
