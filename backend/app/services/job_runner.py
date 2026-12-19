from datetime import datetime, timezone
from sqlalchemy.orm import Session

from ..database import SessionLocal
from ..models import ExecutionJob, LessonRecord, UploadedFile
from .ai_service import AiService


def execute_background_job(job_id: str) -> None:
    """Run an asynchronous analysis/study job and persist structured outputs."""
    db: Session = SessionLocal()
    try:
        job = db.get(ExecutionJob, job_id)
        if not job:
            return
        job.status = "running"
        db.commit()

        payload = job.input_payload or {}
        job_type = job.job_type
        ai = AiService()

        if job_type == "dataset_analysis":
            file_id = payload.get("file_id")
            f = db.get(UploadedFile, file_id) if file_id else None
            if not f or f.user_id != job.user_id:
                raise ValueError("Uploaded file not found for dataset analysis")
            profile = f.profile_summary or {}
            cols = profile.get("column_profiles", [])
            numeric_cols = [c["name"] for c in cols if c.get("dtype") == "numeric"]
            cat_cols = [c["name"] for c in cols if c.get("dtype") != "numeric"]
            recommendations = []
            if numeric_cols:
                recommendations.append(f"Standardize numeric features ({', '.join(numeric_cols[:5])}) before linear/neural models.")
            if cat_cols:
                recommendations.append(f"Encode categorical/text fields ({', '.join(cat_cols[:5])}) with one-hot or target encoding.")
            if any(c.get("missing", 0) > 0 for c in cols):
                recommendations.append("Impute missing values inside cross-validation folds to avoid data leakage.")
            if not recommendations:
                recommendations.append("Verified text/JSON artifact; suitable for retrieval chunking or study reference.")
            job.output_payload = {
                "filename": f.filename,
                "profile": profile,
                "ml_readiness_recommendations": recommendations,
            }
        else:
            lesson_slug = payload.get("lesson_slug")
            lesson = db.get(LessonRecord, lesson_slug) if lesson_slug else None
            prompt = payload.get("prompt") or (
                f"Generate a structured study guide and interview checklist for {lesson.title}"
                if lesson
                else "Create a high-yield ML interview study plan covering regression, deep learning, and LLMs."
            )
            mode = "interview_drill" if job_type == "interview_prep" else "explain"
            result = ai.answer_question(
                db=db,
                question=prompt,
                mode=mode,
                lesson_slug=lesson_slug,
                workspace_id=job.workspace_id,
                user_id=job.user_id,
                provider_override=job.provider,
            )
            job.output_payload = result

        job.status = "completed"
        job.completed_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        job = db.get(ExecutionJob, job_id)
        if job:
            job.status = "failed"
            job.error_message = str(exc)
            job.completed_at = datetime.now(timezone.utc)
            db.commit()
    finally:
        db.close()
