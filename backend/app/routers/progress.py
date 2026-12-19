from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import LessonRecord, User, UserProgress
from ..schemas import ProgressUpdateRequest, VisitProgressRequest
from ..security import get_current_user
from ..services.progress_service import compute_user_learning_state

router = APIRouter(prefix="/api/v1/progress", tags=["progress"])


def _get_or_create_progress(user_id: str, db: Session) -> UserProgress:
    record = db.get(UserProgress, user_id)
    if not record:
        record = UserProgress(
            user_id=user_id,
            completed_slugs=[],
            last_visited_slug=None,
            last_visited_step=1,
            lesson_steps={},
        )
        db.add(record)
        db.flush()
    return record


@router.get("")
def get_progress(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return compute_user_learning_state(user, db)


@router.put("")
def update_progress(
    payload: ProgressUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    valid_slugs = {
        r[0]
        for r in db.query(LessonRecord.slug).filter(LessonRecord.slug != "welcome").all()
    }
    valid_titles = {
        r[0]: r[1]
        for r in db.query(LessonRecord.title, LessonRecord.slug).filter(LessonRecord.slug != "welcome").all()
    }

    record = _get_or_create_progress(user.id, db)

    if payload.done is not None:
        normalized: list[str] = []
        seen: set[str] = set()
        for item in payload.done:
            slug = item if item in valid_slugs else valid_titles.get(item)
            if slug and slug not in seen:
                seen.add(slug)
                normalized.append(slug)
        record.completed_slugs = normalized

    if payload.last_visited_slug and payload.last_visited_slug in valid_slugs:
        record.last_visited_slug = payload.last_visited_slug
        if payload.last_visited_step is not None:
            record.last_visited_step = payload.last_visited_step
            steps_map = dict(record.lesson_steps or {})
            steps_map[payload.last_visited_slug] = payload.last_visited_step
            record.lesson_steps = steps_map

    db.commit()
    return compute_user_learning_state(user, db)


@router.post("/visit")
def record_lesson_visit(
    payload: VisitProgressRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    les = db.get(LessonRecord, payload.lesson_slug)
    if not les or les.slug == "welcome":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")

    paid = bool(user.entitlement and user.entitlement.paid)
    if (not les.is_free) and (not paid):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Pro entitlement required")

    max_step = max(1, len(les.steps or []))
    clamped_step = max(1, min(max_step, payload.step))

    record = _get_or_create_progress(user.id, db)
    record.last_visited_slug = les.slug
    record.last_visited_step = clamped_step
    steps_map = dict(record.lesson_steps or {})
    steps_map[les.slug] = clamped_step
    record.lesson_steps = steps_map

    db.commit()
    return compute_user_learning_state(user, db)
