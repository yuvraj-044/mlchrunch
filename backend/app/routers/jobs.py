from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ExecutionJob, User
from ..schemas import ExecutionJobOut, JobCreateRequest
from ..security import get_current_user
from ..services.job_runner import execute_background_job

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])


@router.get("")
def list_jobs(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    jobs = (
        db.query(ExecutionJob)
        .filter(ExecutionJob.user_id == user.id)
        .order_by(ExecutionJob.created_at.desc())
        .limit(50)
        .all()
    )
    return {
        "jobs": [
            ExecutionJobOut(
                id=j.id,
                workspace_id=j.workspace_id,
                job_type=j.job_type,
                status=j.status,
                provider=j.provider,
                input_payload=j.input_payload,
                output_payload=j.output_payload,
                error_message=j.error_message,
                created_at=j.created_at,
                completed_at=j.completed_at,
            )
            for j in jobs
        ]
    }


@router.post("", status_code=status.HTTP_202_ACCEPTED)
def create_job(
    payload: JobCreateRequest,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    provider = payload.provider or user.preferred_ai_provider or "local-rag"
    job = ExecutionJob(
        user_id=user.id,
        workspace_id=payload.workspace_id,
        job_type=payload.job_type,
        status="queued",
        provider=provider,
        input_payload={
            "file_id": payload.file_id,
            "lesson_slug": payload.lesson_slug,
            "prompt": payload.prompt,
        },
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    background_tasks.add_task(execute_background_job, job.id)
    return {
        "id": job.id,
        "status": job.status,
        "job_type": job.job_type,
        "provider": job.provider,
        "created_at": job.created_at,
    }


@router.get("/{job_id}")
def get_job(job_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    job = db.get(ExecutionJob, job_id)
    if not job or job.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return ExecutionJobOut(
        id=job.id,
        workspace_id=job.workspace_id,
        job_type=job.job_type,
        status=job.status,
        provider=job.provider,
        input_payload=job.input_payload,
        output_payload=job.output_payload,
        error_message=job.error_message,
        created_at=job.created_at,
        completed_at=job.completed_at,
    )
