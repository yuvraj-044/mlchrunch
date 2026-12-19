from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ExerciseAttempt, LessonRecord, User
from ..schemas import ExerciseCheckRequest, ExerciseCheckResponse
from ..security import get_current_user_optional
from .auth import serialize_account

router = APIRouter(prefix="/api/v1", tags=["curriculum"])


def _user_has_pro(user: User | None) -> bool:
    return bool(user and user.entitlement and user.entitlement.paid)


def _sanitize_steps_for_client(steps: list[dict]) -> list[dict]:
    """Strip server-side exercise answers before sending lesson steps to the client."""
    sanitized = []
    for s in steps:
        copy_s = dict(s)
        ex = copy_s.get("exercise")
        if isinstance(ex, dict):
            copy_s["exercise"] = {
                "kind": ex.get("kind", "mcq"),
                "prompt": ex.get("prompt", ""),
                "options": ex.get("options", []),
                "hint": ex.get("hint", ""),
            }
        sanitized.append(copy_s)
    return sanitized


@router.get("/curriculum")
def get_curriculum(
    q: str = Query(default="", max_length=120),
    user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    paid = _user_has_pro(user)
    lessons = db.query(LessonRecord).order_by(LessonRecord.global_order.asc()).all()
    needle = q.strip().lower()

    parts_map: dict[str, dict] = {}
    flat_items = []
    for les in lessons:
        if needle and not (
            needle in les.title.lower()
            or needle in les.part_title.lower()
            or (les.chapter_title or "").lower().__contains__(needle)
            or needle in les.summary.lower()
        ):
            continue

        locked = (not les.is_free) and (not paid)
        item = {
            "slug": les.slug,
            "title": les.title,
            "short_title": les.short_title,
            "part_slug": les.part_slug,
            "part_title": les.part_title,
            "part_order": les.part_order,
            "chapter_title": les.chapter_title,
            "local_order": les.local_order,
            "global_order": les.global_order,
            "duration_minutes": les.duration_minutes,
            "difficulty": les.difficulty,
            "is_free": les.is_free,
            "is_published": les.is_published,
            "locked": locked,
            "summary": les.summary,
            "learn_outcomes": [x[0] for x in les.learn_checkpoints],
            "step_titles": [s["title"] for s in les.steps],
            "step_count": len(les.steps),
        }
        flat_items.append(item)

        if les.part_slug not in parts_map:
            parts_map[les.part_slug] = {
                "part_slug": les.part_slug,
                "part_title": les.part_title,
                "part_order": les.part_order,
                "lessons": [],
            }
        parts_map[les.part_slug]["lessons"].append(item)

    return {
        "account": serialize_account(user),
        "total_lessons": sum(1 for l in lessons if l.slug != "welcome"),
        "free_lessons": sum(1 for l in lessons if l.is_free and l.slug != "welcome"),
        "parts": list(parts_map.values()),
        "items": flat_items,
    }


@router.get("/curriculum/{part_slug}")
def get_part_detail(
    part_slug: str,
    user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    paid = _user_has_pro(user)
    lessons = (
        db.query(LessonRecord)
        .filter(LessonRecord.part_slug == part_slug)
        .order_by(LessonRecord.local_order.asc())
        .all()
    )
    if not lessons:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Curriculum part not found")

    return {
        "part_slug": part_slug,
        "part_title": lessons[0].part_title,
        "part_order": lessons[0].part_order,
        "lessons": [
            {
                "slug": les.slug,
                "title": les.title,
                "short_title": les.short_title,
                "chapter_title": les.chapter_title,
                "local_order": les.local_order,
                "duration_minutes": les.duration_minutes,
                "difficulty": les.difficulty,
                "is_free": les.is_free,
                "locked": (not les.is_free) and (not paid),
                "summary": les.summary,
                "learn_outcomes": [x[0] for x in les.learn_checkpoints],
                "step_titles": [s["title"] for s in les.steps],
            }
            for les in lessons
        ],
    }


@router.get("/lessons/{slug}")
def get_lesson(
    slug: str,
    user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    all_lessons = db.query(LessonRecord).order_by(LessonRecord.global_order.asc()).all()
    idx = next((i for i, l in enumerate(all_lessons) if l.slug == slug), None)
    if idx is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")

    les = all_lessons[idx]
    paid = _user_has_pro(user)

    def _neighbor(offset: int):
        target_i = idx + offset
        if target_i < 0 or target_i >= len(all_lessons):
            return None
        nb = all_lessons[target_i]
        if nb.slug == "welcome":
            return None
        return {
            "slug": nb.slug,
            "title": nb.title,
            "locked": (not nb.is_free) and (not paid),
        }

    prev_les = _neighbor(-1)
    next_les = _neighbor(1)

    if les.slug == "welcome":
        return {
            "account": serialize_account(user),
            "state": {"kind": "welcome"},
            "next": next_les,
            "prev": None,
        }

    if not les.is_published:
        return {
            "account": serialize_account(user),
            "state": {"kind": "soon", "title": les.title},
            "next": next_les,
            "prev": prev_les,
        }

    if (not les.is_free) and (not paid):
        related = [
            {"label": "Related", "slug": r.slug, "title": r.title}
            for r in all_lessons
            if r.part_slug == les.part_slug and r.slug != les.slug
        ][:3]
        links = []
        if prev_les:
            links.append({"label": "Previous", "slug": prev_les["slug"], "title": prev_les["title"]})
        if next_les:
            links.append({"label": "Next", "slug": next_les["slug"], "title": next_les["title"]})
        links.extend(related)

        return {
            "account": serialize_account(user),
            "state": {
                "kind": "locked",
                "slug": les.slug,
                "title": les.title,
                "part_title": les.part_title,
                "difficulty": les.difficulty,
                "duration_minutes": les.duration_minutes,
                "outline": {
                    "sub": les.summary,
                    "learn": [x[0] for x in les.learn_checkpoints],
                    "steps": [s["title"] for s in les.steps],
                    "links": links,
                },
            },
            "next": next_les,
            "prev": prev_les,
        }

    return {
        "account": serialize_account(user),
        "state": {
            "kind": "ok",
            "lesson": {
                "slug": les.slug,
                "title": les.title,
                "part_slug": les.part_slug,
                "part_title": les.part_title,
                "chapter_title": les.chapter_title,
                "duration_minutes": les.duration_minutes,
                "difficulty": les.difficulty,
                "is_free": les.is_free,
                "sub": les.summary,
                "vb": les.view_box,
                "vbM": les.mobile_view_box,
                "legend": les.legend,
                "chips": les.chips,
                "learn": les.learn_checkpoints,
                "steps": _sanitize_steps_for_client(les.steps),
            },
            "glossary": les.glossary_terms,
            "next": next_les,
            "prev": prev_les,
        },
        "next": next_les,
        "prev": prev_les,
    }


@router.post("/lessons/{slug}/exercise/check", response_model=ExerciseCheckResponse)
def check_lesson_exercise(
    slug: str,
    payload: ExerciseCheckRequest,
    user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    les = db.get(LessonRecord, slug)
    if not les:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    if (not les.is_free) and (not _user_has_pro(user)):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Pro entitlement required")
    if payload.step_index >= len(les.steps):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid step index")

    ex = les.steps[payload.step_index].get("exercise")
    if not isinstance(ex, dict):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No exercise configured for this step")

    kind = ex.get("kind", "mcq")
    correct = False
    selected_str = ""
    expected_idx = ex.get("correct_index")

    if kind == "mcq":
        if payload.selected_index is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="selected_index is required")
        selected_str = str(payload.selected_index)
        correct = payload.selected_index == expected_idx
    else:
        ans = (payload.text_answer or "").strip().lower()
        if not ans:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="text_answer is required")
        selected_str = ans
        expected_text = str(ex.get("expected_answer", "")).strip().lower()
        correct = ans == expected_text

    saved = False
    if user:
        db.add(
            ExerciseAttempt(
                user_id=user.id,
                lesson_slug=slug,
                step_index=payload.step_index,
                selected_answer=selected_str,
                is_correct=correct,
            )
        )
        db.commit()
        saved = True

    return ExerciseCheckResponse(
        correct=correct,
        expected_index=expected_idx if kind == "mcq" else None,
        explanation=ex.get("explanation", "Checked against reference criteria."),
        saved=saved,
    )


@router.get("/lessons/{slug}/exercise/attempts")
def get_exercise_attempts(
    slug: str,
    user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    if not user:
        return {"attempts": {}}
    rows = (
        db.query(ExerciseAttempt)
        .filter(ExerciseAttempt.user_id == user.id, ExerciseAttempt.lesson_slug == slug)
        .order_by(ExerciseAttempt.created_at.asc())
        .all()
    )
    latest = {}
    for r in rows:
        latest[str(r.step_index)] = {
            "selected_answer": r.selected_answer,
            "is_correct": r.is_correct,
        }
    return {"attempts": latest}
