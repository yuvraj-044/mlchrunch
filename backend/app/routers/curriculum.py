from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..curriculum_catalog import slugify
from ..database import get_db
from ..models import ExerciseAttempt, LessonRecord, TopicRecord, User, UserProgress
from ..schemas import ExerciseCheckRequest, ExerciseCheckResponse
from ..security import get_current_user_optional
from ..services.progress_service import compute_user_learning_state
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
    all_lessons = db.query(LessonRecord).order_by(LessonRecord.global_order.asc()).all()
    all_topics = db.query(TopicRecord).order_by(TopicRecord.part_order.asc()).all()
    topics_by_slug = {t.part_slug: t for t in all_topics}
    learning_state = compute_user_learning_state(user, db, lessons=all_lessons, topics=all_topics)
    done_set = set(learning_state["done"])
    topic_prog_map = {tp["part_slug"]: tp for tp in learning_state["topics"]}
    lesson_steps_map = learning_state["lesson_steps"]
    lesson_quiz_map = learning_state["quiz_summary"]["lesson_quizzes"]
    needle = q.strip().lower()

    parts_map: dict[str, dict] = {}
    flat_items = []
    for les in all_lessons:
        if needle and not (
            needle in les.title.lower()
            or needle in les.part_title.lower()
            or (les.chapter_title or "").lower().__contains__(needle)
            or needle in les.summary.lower()
        ):
            continue

        locked = (not les.is_free) and (not paid)
        qstat = lesson_quiz_map.get(les.slug, {"attempted": 0, "solved": 0, "total": 0})
        item = {
            "slug": les.slug,
            "title": les.title,
            "short_title": les.short_title,
            "part_slug": les.part_slug,
            "part_title": les.part_title,
            "part_order": les.part_order,
            "chapter_title": les.chapter_title,
            "chapter_slug": slugify(les.chapter_title) if les.chapter_title else None,
            "local_order": les.local_order,
            "global_order": les.global_order,
            "duration_minutes": les.duration_minutes,
            "difficulty": les.difficulty,
            "is_free": les.is_free,
            "is_published": les.is_published,
            "locked": locked,
            "completed": les.slug in done_set,
            "last_step": lesson_steps_map.get(les.slug, 1),
            "quiz_status": qstat,
            "summary": les.summary,
            "learn_outcomes": [x[0] for x in les.learn_checkpoints],
            "step_titles": [s["title"] for s in les.steps],
            "step_count": len(les.steps),
        }
        flat_items.append(item)

        if les.part_slug not in parts_map:
            t = topics_by_slug.get(les.part_slug)
            tp = topic_prog_map.get(les.part_slug, {"completed_count": 0, "total_count": 0, "percent": 0})
            parts_map[les.part_slug] = {
                "part_slug": les.part_slug,
                "part_title": les.part_title,
                "part_order": les.part_order,
                "introduction": t.introduction if t else "",
                "summary": t.summary if t else "",
                "subtopics_count": len(t.subtopics_meta) if t else 0,
                "learning_objectives": t.learning_objectives if t else [],
                "progress": {
                    "completed_count": tp["completed_count"],
                    "total_count": tp["total_count"],
                    "percent": tp["percent"],
                },
                "lessons": [],
            }
        parts_map[les.part_slug]["lessons"].append(item)

    return {
        "account": serialize_account(user),
        "total_lessons": sum(1 for l in all_lessons if l.slug != "welcome"),
        "free_lessons": sum(1 for l in all_lessons if l.is_free and l.slug != "welcome"),
        "progress": learning_state,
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
    lessons = [
        l
        for l in (
            db.query(LessonRecord)
            .filter(LessonRecord.part_slug == part_slug)
            .order_by(LessonRecord.local_order.asc())
            .all()
        )
        if l.slug != "welcome"
    ]
    if not lessons:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Curriculum part not found")

    all_lessons = db.query(LessonRecord).order_by(LessonRecord.global_order.asc()).all()
    ordered_topics = db.query(TopicRecord).order_by(TopicRecord.part_order.asc()).all()
    learning_state = compute_user_learning_state(user, db, lessons=all_lessons, topics=ordered_topics)
    done_set = set(learning_state["done"])
    lesson_steps_map = learning_state["lesson_steps"]
    lesson_quiz_map = learning_state["quiz_summary"]["lesson_quizzes"]
    subtopic_prog_map = {(sp["part_slug"], sp["subtopic_slug"]): sp for sp in learning_state["subtopics"]}
    topic_prog_map = {tp["part_slug"]: tp for tp in learning_state["topics"]}

    topic = db.get(TopicRecord, part_slug)
    all_topics = {t.part_slug: t for t in ordered_topics}
    t_idx = next((i for i, t in enumerate(ordered_topics) if t.part_slug == part_slug), None)
    prev_topic = (
        {"part_slug": ordered_topics[t_idx - 1].part_slug, "part_title": ordered_topics[t_idx - 1].part_title}
        if t_idx is not None and t_idx > 0
        else None
    )
    next_topic = (
        {"part_slug": ordered_topics[t_idx + 1].part_slug, "part_title": ordered_topics[t_idx + 1].part_title}
        if t_idx is not None and t_idx + 1 < len(ordered_topics)
        else None
    )
    lessons_by_slug = {l.slug: l for l in all_lessons}

    subtopic_counts: dict[str, int] = {}
    for les in lessons:
        if les.chapter_title:
            subtopic_counts[les.chapter_title] = subtopic_counts.get(les.chapter_title, 0) + 1

    subtopics_meta = []
    for st in (topic.subtopics_meta if topic else []):
        if not st.get("title"):
            continue
        sslug = slugify(st["title"])
        sp = subtopic_prog_map.get((part_slug, sslug), {})
        subtopics_meta.append(
            {
                "slug": sslug,
                "title": st["title"],
                "description": st.get("description", ""),
                "lesson_count": subtopic_counts.get(st["title"], 0),
                "completed_count": sp.get("completed_count", 0),
                "percent": sp.get("percent", 0),
            }
        )

    prerequisites = [
        {
            "slug": pslug,
            "title": lessons_by_slug[pslug].title,
            "part_slug": lessons_by_slug[pslug].part_slug,
            "locked": (not lessons_by_slug[pslug].is_free) and (not paid),
        }
        for pslug in (topic.prerequisite_slugs if topic else [])
        if pslug in lessons_by_slug
    ]
    related_topics = [
        {
            "part_slug": tslug,
            "part_title": all_topics[tslug].part_title,
            "summary": all_topics[tslug].summary,
        }
        for tslug in (topic.related_topic_slugs if topic else [])
        if tslug in all_topics
    ]

    tp = topic_prog_map.get(
        part_slug,
        {"completed_count": 0, "total_count": len(lessons), "percent": 0},
    )

    return {
        "part_slug": part_slug,
        "part_title": lessons[0].part_title,
        "part_order": lessons[0].part_order,
        "progress": {
            "completed_count": tp["completed_count"],
            "total_count": tp["total_count"],
            "percent": tp["percent"],
        },
        "prev_topic": prev_topic,
        "next_topic": next_topic,
        "topic": {
            "part_slug": part_slug,
            "part_title": lessons[0].part_title,
            "introduction": topic.introduction if topic else "",
            "learning_objectives": topic.learning_objectives if topic else [],
            "prerequisites": prerequisites,
            "subtopics_meta": subtopics_meta,
            "summary": topic.summary if topic else "",
            "practical_applications": topic.practical_applications if topic else [],
            "related_topics": related_topics,
        },
        "lessons": [
            {
                "slug": les.slug,
                "title": les.title,
                "short_title": les.short_title,
                "chapter_title": les.chapter_title,
                "chapter_slug": slugify(les.chapter_title) if les.chapter_title else None,
                "local_order": les.local_order,
                "global_order": les.global_order,
                "duration_minutes": les.duration_minutes,
                "difficulty": les.difficulty,
                "is_free": les.is_free,
                "locked": (not les.is_free) and (not paid),
                "completed": les.slug in done_set,
                "last_step": lesson_steps_map.get(les.slug, 1),
                "quiz_status": lesson_quiz_map.get(les.slug, {"attempted": 0, "solved": 0, "total": 0}),
                "summary": les.summary,
                "learn_outcomes": [x[0] for x in les.learn_checkpoints],
                "step_titles": [s["title"] for s in les.steps],
            }
            for les in lessons
        ],
    }


@router.get("/curriculum/{part_slug}/{subtopic_slug}")
def get_subtopic_detail(
    part_slug: str,
    subtopic_slug: str,
    user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    paid = _user_has_pro(user)
    topic = db.get(TopicRecord, part_slug)
    part_lessons = [
        l
        for l in (
            db.query(LessonRecord)
            .filter(LessonRecord.part_slug == part_slug)
            .order_by(LessonRecord.local_order.asc())
            .all()
        )
        if l.slug != "welcome"
    ]
    if not topic or not part_lessons:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Curriculum part not found")

    sub_lessons = [
        l for l in part_lessons if l.chapter_title and slugify(l.chapter_title) == subtopic_slug
    ]
    if not sub_lessons:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Curriculum subtopic not found")

    chapter_title = sub_lessons[0].chapter_title or ""
    sub_meta = next(
        (st for st in (topic.subtopics_meta or []) if st.get("title") == chapter_title),
        {"title": chapter_title, "description": ""},
    )

    all_lessons = db.query(LessonRecord).order_by(LessonRecord.global_order.asc()).all()
    all_topics = db.query(TopicRecord).order_by(TopicRecord.part_order.asc()).all()
    learning_state = compute_user_learning_state(user, db, lessons=all_lessons, topics=all_topics)
    done_set = set(learning_state["done"])
    lesson_steps_map = learning_state["lesson_steps"]
    lesson_quiz_map = learning_state["quiz_summary"]["lesson_quizzes"]
    subtopic_prog_map = {(sp["part_slug"], sp["subtopic_slug"]): sp for sp in learning_state["subtopics"]}

    ordered_subtopics: list[dict[str, str]] = []
    seen_pairs: set[tuple[str, str]] = set()
    for l in all_lessons:
        if l.slug == "welcome" or not l.chapter_title:
            continue
        sslug = slugify(l.chapter_title)
        pair = (l.part_slug, sslug)
        if pair not in seen_pairs:
            seen_pairs.add(pair)
            ordered_subtopics.append(
                {
                    "part_slug": l.part_slug,
                    "part_title": l.part_title,
                    "subtopic_slug": sslug,
                    "title": l.chapter_title,
                }
            )

    cur_idx = next(
        (i for i, item in enumerate(ordered_subtopics) if item["part_slug"] == part_slug and item["subtopic_slug"] == subtopic_slug),
        None,
    )
    prev_subtopic = ordered_subtopics[cur_idx - 1] if cur_idx is not None and cur_idx > 0 else None
    next_subtopic = (
        ordered_subtopics[cur_idx + 1]
        if cur_idx is not None and cur_idx + 1 < len(ordered_subtopics)
        else None
    )

    sp = subtopic_prog_map.get(
        (part_slug, subtopic_slug),
        {
            "completed_count": sum(1 for l in sub_lessons if l.slug in done_set),
            "total_count": len(sub_lessons),
            "percent": 0,
        },
    )

    return {
        "part_slug": part_slug,
        "part_title": topic.part_title,
        "part_order": topic.part_order,
        "progress": {
            "completed_count": sp["completed_count"],
            "total_count": sp["total_count"],
            "percent": sp["percent"],
        },
        "subtopic": {
            "slug": subtopic_slug,
            "title": chapter_title,
            "description": sub_meta.get("description", ""),
        },
        "prev_subtopic": prev_subtopic,
        "next_subtopic": next_subtopic,
        "lessons": [
            {
                "slug": les.slug,
                "title": les.title,
                "short_title": les.short_title,
                "part_slug": les.part_slug,
                "part_title": les.part_title,
                "chapter_title": les.chapter_title,
                "chapter_slug": subtopic_slug,
                "local_order": les.local_order,
                "global_order": les.global_order,
                "duration_minutes": les.duration_minutes,
                "difficulty": les.difficulty,
                "is_free": les.is_free,
                "locked": (not les.is_free) and (not paid),
                "completed": les.slug in done_set,
                "last_step": lesson_steps_map.get(les.slug, 1),
                "quiz_status": lesson_quiz_map.get(les.slug, {"attempted": 0, "solved": 0, "total": 0}),
                "summary": les.summary,
                "learn_outcomes": [x[0] for x in les.learn_checkpoints],
                "step_titles": [s["title"] for s in les.steps],
            }
            for les in sub_lessons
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

    lessons_by_slug = {l.slug: l for l in all_lessons}
    excluded_slugs = {les.slug, "welcome"}
    if prev_les:
        excluded_slugs.add(prev_les["slug"])
    if next_les:
        excluded_slugs.add(next_les["slug"])

    chapter_siblings = [
        {"label": "Related", "slug": r.slug, "title": r.title, "locked": (not r.is_free) and (not paid)}
        for r in all_lessons
        if r.slug not in excluded_slugs
        and (
            (les.chapter_title is not None and r.chapter_title == les.chapter_title)
            or (les.chapter_title is None and r.part_slug == les.part_slug)
        )
    ][:4]

    curated_related = [
        {
            "label": "Related",
            "slug": rslug,
            "title": lessons_by_slug[rslug].title,
            "locked": (not lessons_by_slug[rslug].is_free) and (not paid),
        }
        for rslug in (les.related_slugs or [])
        if rslug in lessons_by_slug and rslug not in excluded_slugs
    ][:4]

    related = chapter_siblings or curated_related

    prerequisites = [
        {
            "slug": pslug,
            "title": lessons_by_slug[pslug].title,
            "part_slug": lessons_by_slug[pslug].part_slug,
            "locked": (not lessons_by_slug[pslug].is_free) and (not paid),
        }
        for pslug in (les.prerequisite_slugs or [])
        if pslug in lessons_by_slug
    ]

    if (not les.is_free) and (not paid):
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
                "part_slug": les.part_slug,
                "part_title": les.part_title,
                "chapter_title": les.chapter_title,
                "chapter_slug": slugify(les.chapter_title) if les.chapter_title else None,
                "difficulty": les.difficulty,
                "duration_minutes": les.duration_minutes,
                "outline": {
                    "sub": les.summary,
                    "learn": [x[0] for x in les.learn_checkpoints],
                    "steps": [s["title"] for s in les.steps],
                    "links": links,
                    "prerequisites": prerequisites,
                    "related": related,
                    "practical_applications": les.practical_applications or [],
                    "common_mistakes": les.common_mistakes or [],
                },
            },
            "next": next_les,
            "prev": prev_les,
        }

    user_prog = db.get(UserProgress, user.id) if user else None
    done_set = set(user_prog.completed_slugs or []) if user_prog else set()
    lesson_steps_map = (user_prog.lesson_steps or {}) if user_prog else {}
    saved_step = lesson_steps_map.get(les.slug, 1)
    if not isinstance(saved_step, int) or saved_step < 1:
        saved_step = 1
    saved_step = min(max(1, len(les.steps or [])), saved_step)

    ex_steps = [i for i, s in enumerate(les.steps or []) if isinstance(s.get("exercise"), dict)]
    quiz_status = {"attempted": 0, "solved": 0, "total": len(ex_steps)}
    if user and ex_steps:
        att_rows = (
            db.query(ExerciseAttempt)
            .filter(ExerciseAttempt.user_id == user.id, ExerciseAttempt.lesson_slug == les.slug)
            .order_by(ExerciseAttempt.created_at.asc())
            .all()
        )
        latest_att = {r.step_index: bool(r.is_correct) for r in att_rows}
        quiz_status = {
            "attempted": sum(1 for si in ex_steps if si in latest_att),
            "solved": sum(1 for si in ex_steps if latest_att.get(si) is True),
            "total": len(ex_steps),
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
                "chapter_slug": slugify(les.chapter_title) if les.chapter_title else None,
                "duration_minutes": les.duration_minutes,
                "difficulty": les.difficulty,
                "is_free": les.is_free,
                "completed": les.slug in done_set,
                "last_step": saved_step,
                "quiz_status": quiz_status,
                "sub": les.summary,
                "vb": les.view_box,
                "vbM": les.mobile_view_box,
                "legend": les.legend,
                "chips": les.chips,
                "learn": les.learn_checkpoints,
                "steps": _sanitize_steps_for_client(les.steps),
                "prerequisites": prerequisites,
                "related": related,
                "practical_applications": les.practical_applications or [],
                "common_mistakes": les.common_mistakes or [],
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
    lesson_quiz = None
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
        ex_steps = [i for i, s in enumerate(les.steps or []) if isinstance(s.get("exercise"), dict)]
        rows = (
            db.query(ExerciseAttempt)
            .filter(ExerciseAttempt.user_id == user.id, ExerciseAttempt.lesson_slug == slug)
            .order_by(ExerciseAttempt.created_at.asc())
            .all()
        )
        latest = {r.step_index: bool(r.is_correct) for r in rows}
        lesson_quiz = {
            "attempted": sum(1 for si in ex_steps if si in latest),
            "solved": sum(1 for si in ex_steps if latest.get(si) is True),
            "total": len(ex_steps),
        }

    return ExerciseCheckResponse(
        correct=correct,
        expected_index=expected_idx if kind == "mcq" else None,
        explanation=ex.get("explanation", "Checked against reference criteria."),
        saved=saved,
        lesson_quiz=lesson_quiz,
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
