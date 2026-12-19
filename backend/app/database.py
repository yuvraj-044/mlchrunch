from pathlib import Path
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import get_settings


class Base(DeclarativeBase):
    pass


def _build_engine():
    settings = get_settings()
    url = settings.database_url
    connect_args = {}
    if url.startswith("sqlite"):
        db_path = url.replace("sqlite:///", "", 1)
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        connect_args = {"check_same_thread": False}
    return create_engine(url, connect_args=connect_args, future=True)


engine = _build_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def ensure_schema_columns(target_engine) -> None:
    """Idempotently add new columns to existing local SQLite tables."""
    inspector = inspect(target_engine)
    tables = set(inspector.get_table_names())

    migrations: list[tuple[str, list[tuple[str, str]]]] = [
        (
            "lessons",
            [
                ("prerequisite_slugs", "JSON NOT NULL DEFAULT '[]'"),
                ("related_slugs", "JSON NOT NULL DEFAULT '[]'"),
                ("practical_applications", "JSON NOT NULL DEFAULT '[]'"),
                ("common_mistakes", "JSON NOT NULL DEFAULT '[]'"),
            ],
        ),
        (
            "user_progress",
            [
                ("last_visited_slug", "VARCHAR(160)"),
                ("last_visited_step", "INTEGER NOT NULL DEFAULT 1"),
                ("lesson_steps", "JSON NOT NULL DEFAULT '{}'"),
            ],
        ),
    ]

    with target_engine.begin() as conn:
        for table_name, additions in migrations:
            if table_name not in tables:
                continue
            existing = {col["name"] for col in inspector.get_columns(table_name)}
            for col_name, ddl in additions:
                if col_name not in existing:
                    conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {ddl}"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
