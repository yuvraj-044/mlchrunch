from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import LessonRecord, User, UserProgress
from ..schemas import ProgressUpdateRequest
from ..security import get_current_user

router = APIRouter(prefix="/api/v1/progress", tags=["progress"])


@router.get("")
def get_progress(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    record = db.get(UserProgress, user.id)
    done = record.completed_slugs if record else []
    return {"done": done}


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
    # Normalize either slugs or titles to canonical slugs, deduplicated in order
    normalized: list[str] = []
    seen: set[str] = set()
    for item in payload.done:
        slug = item if item in valid_slugs else valid_titles.get(item)
        if slug and slug not in seen:
            seen.add(slug)
            normalized.append(slug)

    record = db.get(UserProgress, user.id)
    if not record:
        record = UserProgress(user_id=user.id, completed_slugs=normalized)
        db.add(record)
    else:
        record.completed_slugs = normalized
    db.commit()
    return {"done": normalized}
