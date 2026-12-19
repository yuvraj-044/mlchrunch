from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ExecutionJob, IntegrationConfig, User
from ..schemas import AiAskRequest
from ..security import get_current_user_optional
from ..services.ai_service import AiService

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])


@router.post("/ask")
def ask_ai_tutor(
    payload: AiAskRequest,
    user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    ai = AiService()
    provider = payload.provider or (user.preferred_ai_provider if user else "local-rag")

    model_override = None
    endpoint_override = None
    if user:
        cfg = (
            db.query(IntegrationConfig)
            .filter(IntegrationConfig.user_id == user.id, IntegrationConfig.provider == provider)
            .first()
        )
        if cfg and cfg.is_enabled:
            model_override = cfg.model_name or None
            endpoint_override = cfg.endpoint_url or None

    result = ai.answer_question(
        db=db,
        question=payload.question,
        mode=payload.mode,
        lesson_slug=payload.lesson_slug,
        workspace_id=payload.workspace_id,
        user_id=user.id if user else None,
        provider_override=provider,
        model_override=model_override,
        endpoint_override=endpoint_override,
    )

    job_id = None
    if user:
        job = ExecutionJob(
            user_id=user.id,
            workspace_id=payload.workspace_id,
            job_type=f"ai_{payload.mode}",
            status="completed",
            provider=result["provider_used"],
            input_payload={
                "question": payload.question,
                "lesson_slug": payload.lesson_slug,
                "mode": payload.mode,
            },
            output_payload=result,
            completed_at=datetime.now(timezone.utc),
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        job_id = job.id

    return {**result, "job_id": job_id}
