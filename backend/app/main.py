from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import Base, SessionLocal, engine, ensure_schema_columns
from .routers import ai, auth, billing, curriculum, glossary, health, integrations, jobs, progress, workspaces
from .seed import seed_database


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_schema_columns(engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="ByteML API",
        version="1.0.0",
        description="Independent AI/ML Interactive Learning Platform API",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_url, "http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    for r in (
        health.router,
        auth.router,
        curriculum.router,
        glossary.router,
        progress.router,
        billing.router,
        workspaces.router,
        ai.router,
        jobs.router,
        integrations.router,
    ):
        app.include_router(r)

    return app


app = create_app()
