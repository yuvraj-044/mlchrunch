from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import LessonRecord, User
from ..security import get_current_user_optional
from .auth import serialize_account

router = APIRouter(prefix="/api/v1", tags=["curriculum"])


def _user_has_pro(user: User | None) -> bool:
    return bool(user and user.entitlement and user.entitlement.paid)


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
        # Enforce strict server-side gating: never return steps or SVG payload to unentitled requests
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
                "steps": les.steps,
            },
            "glossary": les.glossary_terms,
            "next": next_les,
            "prev": prev_les,
        },
        "next": next_les,
        "prev": prev_les,
    }
