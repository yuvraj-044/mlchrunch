"""Shared user-isolated learning state, topic/subtopic progress, and quiz summary calculations."""

from sqlalchemy.orm import Session

from ..curriculum_catalog import slugify
from ..models import ExerciseAttempt, LessonRecord, TopicRecord, User, UserProgress


def _empty_summary(lessons: list[LessonRecord], topics: list[TopicRecord]) -> dict:
    countable = [l for l in lessons if l.slug != "welcome"]
    total_exercises = sum(
        sum(1 for s in (l.steps or []) if isinstance(s.get("exercise"), dict))
        for l in countable
    )
    return {
        "done": [],
        "total_lessons": len(countable),
        "completed_count": 0,
        "overall_percent": 0,
        "last_visited": None,
        "resume_target": None,
        "lesson_steps": {},
        "topics": [
            {
                "part_slug": t.part_slug,
                "part_title": t.part_title,
                "completed_count": 0,
                "total_count": sum(1 for l in countable if l.part_slug == t.part_slug),
                "percent": 0,
            }
            for t in topics
        ],
        "subtopics": [],
        "quiz_summary": {
            "attempted_count": 0,
            "solved_count": 0,
            "total_exercises": total_exercises,
            "lesson_quizzes": {},
        },
    }


def compute_user_learning_state(
    user: User | None,
    db: Session,
    lessons: list[LessonRecord] | None = None,
    topics: list[TopicRecord] | None = None,
) -> dict:
    """Compute real completion, per-topic/subtopic progress, last visited, resume target, and quiz stats for one user."""
    if lessons is None:
        lessons = db.query(LessonRecord).order_by(LessonRecord.global_order.asc()).all()
    if topics is None:
        topics = db.query(TopicRecord).order_by(TopicRecord.part_order.asc()).all()

    if not user:
        return _empty_summary(lessons, topics)

    countable = [l for l in lessons if l.slug != "welcome"]
    by_slug = {l.slug: l for l in countable}
    paid = bool(user.entitlement and user.entitlement.paid)

    progress_row = db.get(UserProgress, user.id)
    raw_done = progress_row.completed_slugs if progress_row else []
    done_slugs = [s for s in raw_done if s in by_slug]
    done_set = set(done_slugs)

    lesson_steps_raw = (progress_row.lesson_steps if progress_row else {}) or {}
    lesson_steps: dict[str, int] = {}
    for slug, step_val in lesson_steps_raw.items():
        if slug in by_slug and isinstance(step_val, int):
            max_step = max(1, len(by_slug[slug].steps or []))
            lesson_steps[slug] = max(1, min(max_step, step_val))

    last_visited = None
    if progress_row and progress_row.last_visited_slug and progress_row.last_visited_slug in by_slug:
        les = by_slug[progress_row.last_visited_slug]
        total_steps = max(1, len(les.steps or []))
        clamped_step = max(1, min(total_steps, int(progress_row.last_visited_step or 1)))
        last_visited = {
            "slug": les.slug,
            "title": les.title,
            "short_title": les.short_title,
            "part_slug": les.part_slug,
            "part_title": les.part_title,
            "chapter_title": les.chapter_title,
            "chapter_slug": slugify(les.chapter_title) if les.chapter_title else None,
            "step": clamped_step,
            "total_steps": total_steps,
            "completed": les.slug in done_set,
            "locked": (not les.is_free) and (not paid),
        }

    # Resume target: prefer an active unfinished last_visited lesson if accessible;
    # otherwise the first uncompleted accessible lesson in global order.
    resume_target = None
    if last_visited and not last_visited["locked"] and not last_visited["completed"]:
        resume_target = {
            "slug": last_visited["slug"],
            "title": last_visited["title"],
            "part_title": last_visited["part_title"],
            "step": last_visited["step"],
            "total_steps": last_visited["total_steps"],
            "reason": "last_visited",
        }
    else:
        next_les = next((l for l in countable if l.slug not in done_set and (l.is_free or paid)), None)
        if next_les:
            total_steps = max(1, len(next_les.steps or []))
            saved_step = lesson_steps.get(next_les.slug, 1)
            resume_target = {
                "slug": next_les.slug,
                "title": next_les.title,
                "part_title": next_les.part_title,
                "step": max(1, min(total_steps, saved_step)),
                "total_steps": total_steps,
                "reason": "next_uncompleted",
            }
        elif last_visited and not last_visited["locked"]:
            resume_target = {
                "slug": last_visited["slug"],
                "title": last_visited["title"],
                "part_title": last_visited["part_title"],
                "step": last_visited["step"],
                "total_steps": last_visited["total_steps"],
                "reason": "review_last",
            }

    # Topic progress
    topic_progress_list: list[dict] = []
    for t in topics:
        part_lessons = [l for l in countable if l.part_slug == t.part_slug]
        total_cnt = len(part_lessons)
        comp_cnt = sum(1 for l in part_lessons if l.slug in done_set)
        pct = round((comp_cnt / total_cnt) * 100) if total_cnt > 0 else 0
        topic_progress_list.append(
            {
                "part_slug": t.part_slug,
                "part_title": t.part_title,
                "completed_count": comp_cnt,
                "total_count": total_cnt,
                "percent": pct,
            }
        )

    # Subtopic progress (preserving curriculum order)
    subtopic_buckets: list[dict] = []
    sub_idx_map: dict[tuple[str, str], int] = {}
    for l in countable:
        if not l.chapter_title:
            continue
        sslug = slugify(l.chapter_title)
        key = (l.part_slug, sslug)
        if key not in sub_idx_map:
            sub_idx_map[key] = len(subtopic_buckets)
            subtopic_buckets.append(
                {
                    "part_slug": l.part_slug,
                    "subtopic_slug": sslug,
                    "title": l.chapter_title,
                    "completed_count": 0,
                    "total_count": 0,
                    "percent": 0,
                }
            )
        bucket = subtopic_buckets[sub_idx_map[key]]
        bucket["total_count"] += 1
        if l.slug in done_set:
            bucket["completed_count"] += 1

    for b in subtopic_buckets:
        b["percent"] = round((b["completed_count"] / b["total_count"]) * 100) if b["total_count"] > 0 else 0

    # User-specific Exercise / Quiz results (latest attempt per (lesson_slug, step_index))
    attempts = (
        db.query(ExerciseAttempt)
        .filter(ExerciseAttempt.user_id == user.id)
        .order_by(ExerciseAttempt.created_at.asc())
        .all()
    )
    latest_by_pair: dict[tuple[str, int], bool] = {}
    for a in attempts:
        latest_by_pair[(a.lesson_slug, a.step_index)] = bool(a.is_correct)

    total_exercises = 0
    lesson_quizzes: dict[str, dict] = {}
    for l in countable:
        ex_steps = [i for i, s in enumerate(l.steps or []) if isinstance(s.get("exercise"), dict)]
        ex_total = len(ex_steps)
        total_exercises += ex_total
        attempted = sum(1 for si in ex_steps if (l.slug, si) in latest_by_pair)
        solved = sum(1 for si in ex_steps if latest_by_pair.get((l.slug, si)) is True)
        if ex_total > 0 or attempted > 0:
            lesson_quizzes[l.slug] = {
                "attempted": attempted,
                "solved": solved,
                "total": ex_total,
            }

    total_cnt = len(countable)
    completed_cnt = len(done_set)
    overall_pct = round((completed_cnt / total_cnt) * 100) if total_cnt > 0 else 0

    return {
        "done": done_slugs,
        "total_lessons": total_cnt,
        "completed_count": completed_cnt,
        "overall_percent": overall_pct,
        "last_visited": last_visited,
        "resume_target": resume_target,
        "lesson_steps": lesson_steps,
        "topics": topic_progress_list,
        "subtopics": subtopic_buckets,
        "quiz_summary": {
            "attempted_count": len(latest_by_pair),
            "solved_count": sum(1 for v in latest_by_pair.values() if v),
            "total_exercises": total_exercises,
            "lesson_quizzes": lesson_quizzes,
        },
    }
