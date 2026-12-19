from datetime import datetime, timezone
from sqlalchemy.orm import Session

from .curriculum_catalog import build_curriculum_records, build_topic_records
from .glossary_catalog import build_glossary_records
from .models import (
    Entitlement,
    GlossaryEntry,
    LessonNote,
    LessonRecord,
    TopicRecord,
    UploadedFile,
    User,
    UserProgress,
    Workspace,
)
from .security import hash_password
from .services.profiler_service import profile_uploaded_bytes
from .services.storage_service import StorageService


DEMO_FREE_EMAIL = "demo_free@byteml.dev"
DEMO_PRO_EMAIL = "demo_pro@byteml.dev"
DEMO_PASSWORD = "DemoUser123!"

SAMPLE_CSV = b"""size_sqft,bedrooms,age_years,neighborhood,price_usd
1000,2,18,North,145000
1500,3,12,North,185000
2000,3,10,Central,255000
2500,4,8,Central,335000
3000,4,5,South,375000
3500,4,4,South,420000
4000,5,3,West,425000
4500,5,2,West,490000
"""


def seed_database(db: Session) -> dict[str, int]:
    """Idempotently populate glossary, 111 curriculum entries, demo users, and sample workspace."""
    glossary_records = build_glossary_records()
    existing_glossary = {g.slug for g in db.query(GlossaryEntry.slug).all()}
    glossary_added = 0
    for rec in glossary_records:
        if rec["slug"] not in existing_glossary:
            db.add(GlossaryEntry(**rec))
            glossary_added += 1
    db.flush()

    topic_records = build_topic_records()
    existing_topics = {t.part_slug: t for t in db.query(TopicRecord).all()}
    for trec in topic_records:
        existing_t = existing_topics.get(trec["part_slug"])
        if existing_t is None:
            db.add(TopicRecord(**trec))
        else:
            for key, value in trec.items():
                if getattr(existing_t, key) != value:
                    setattr(existing_t, key, value)
    db.flush()

    lesson_records = build_curriculum_records(glossary_records)
    existing_lessons = {l.slug: l for l in db.query(LessonRecord).all()}
    lessons_added = 0
    for rec in lesson_records:
        existing = existing_lessons.get(rec["slug"])
        if existing is None:
            db.add(LessonRecord(**rec))
            lessons_added += 1
        else:
            for key, value in rec.items():
                if getattr(existing, key) != value:
                    setattr(existing, key, value)
    db.flush()

    users_added = 0
    demo_specs = [
        (DEMO_FREE_EMAIL, "Demo Learner (Free)", "free", False, ["how-netflix-picks-your-next-show"]),
        (DEMO_PRO_EMAIL, "Demo Pro Learner", "pro", True, ["how-netflix-picks-your-next-show", "vectors-and-matrices", "linear-regression"]),
    ]

    storage = StorageService()

    for email, name, plan, paid, initial_done in demo_specs:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            user = User(
                email=email,
                display_name=name,
                password_hash=hash_password(DEMO_PASSWORD),
                theme="light",
                preferred_ai_provider="local-rag",
                is_demo=True,
            )
            db.add(user)
            db.flush()
            users_added += 1

            db.add(
                Entitlement(
                    user_id=user.id,
                    plan=plan,
                    paid=paid,
                    amount_cents=999 if paid else None,
                    currency="usd",
                    purchased_at=datetime.now(timezone.utc) if paid else None,
                )
            )
            db.add(UserProgress(user_id=user.id, completed_slugs=initial_done))

            ws = Workspace(
                user_id=user.id,
                name="ML Interview Prep Studio",
                description="Datasets, regression experiments, and lesson study notes.",
            )
            db.add(ws)
            db.flush()

            rel_path = storage.save_file(user.id, ws.id, "house_prices_sample.csv", SAMPLE_CSV, "text/csv")
            profile = profile_uploaded_bytes("house_prices_sample.csv", SAMPLE_CSV)
            db.add(
                UploadedFile(
                    workspace_id=ws.id,
                    user_id=user.id,
                    filename="house_prices_sample.csv",
                    content_type="text/csv",
                    size_bytes=len(SAMPLE_CSV),
                    storage_path=rel_path,
                    profile_summary=profile,
                )
            )
            db.add(
                LessonNote(
                    user_id=user.id,
                    workspace_id=ws.id,
                    lesson_slug="linear-regression",
                    content="Key formula: MSE = mean((y - y_hat)^2). Remember to standardize features before running gradient descent.",
                )
            )

    db.commit()
    return {
        "glossary_added": glossary_added,
        "lessons_added": lessons_added,
        "demo_users_added": users_added,
    }
