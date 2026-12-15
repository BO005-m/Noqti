from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pathlib import Path
from sqlalchemy import inspect, text
from .config import get_settings
from .database import engine, Base
from .models import (
    User, Role, School, Class, Student,
    GradeSheet, GradeSheetStatus, Grade,
    Upload, Report
)
from .api import (
    auth_router,
    users_router,
    schools_router,
    classes_router,
    students_router,
    grade_sheets_router,
    grades_router,
    analytics_router,
    reports_router,
    uploads_router
)

settings = get_settings()


def init_database() -> None:
    """Create tables and apply lightweight additive schema fixes for existing DBs."""
    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    if "classes" in inspector.get_table_names():
        columns = {col["name"] for col in inspector.get_columns("classes")}
        if "level" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE classes ADD COLUMN level VARCHAR(100) NULL"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_database()
    yield


app = FastAPI(
    title="Noqti API",
    description="API for Noqti - Grade management platform",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware: never combine wildcard origins with allow_credentials=True
cors_origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()]
allow_all = "*" in cors_origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if allow_all else cors_origins,
    allow_credentials=not allow_all,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(schools_router, prefix="/api")
app.include_router(classes_router, prefix="/api")
app.include_router(students_router, prefix="/api")
app.include_router(grade_sheets_router, prefix="/api")
app.include_router(grades_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
app.include_router(reports_router, prefix="/api")
app.include_router(uploads_router, prefix="/api")

# Resolve frontend directory for both local layout (../frontend) and Docker (/app/frontend)
_repo_frontend = (Path(__file__).parent.parent.parent / "frontend").resolve()
_app_frontend = (Path(__file__).parent.parent / "frontend").resolve()
frontend_dir = _repo_frontend if _repo_frontend.exists() else _app_frontend


def _safe_frontend_file(relative_path: str) -> Path | None:
    if not frontend_dir.exists():
        return None
    candidate = (frontend_dir / relative_path.lstrip("/")).resolve()
    if not candidate.is_relative_to(frontend_dir):
        return None
    if candidate.is_file():
        return candidate
    return None


@app.get("/")
async def root():
    index_file = _safe_frontend_file("index.html")
    if not index_file:
        raise HTTPException(status_code=404, detail="Frontend not found")
    return FileResponse(index_file)


@app.get("/{page}.html")
async def serve_html_page(page: str):
    file_path = _safe_frontend_file(f"{page}.html")
    if not file_path:
        raise HTTPException(status_code=404, detail="Page not found")
    return FileResponse(file_path)


@app.middleware("http")
async def serve_static(request: Request, call_next):
    path = request.url.path
    if path.startswith("/api"):
        return await call_next(request)

    file_path = _safe_frontend_file(path)
    if file_path is not None:
        return FileResponse(file_path)

    return await call_next(request)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
