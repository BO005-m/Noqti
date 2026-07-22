from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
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

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Noqti API",
    description="API for Noqti - Grade management platform",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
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

# Frontend directory
frontend_dir = Path(__file__).parent.parent.parent / "frontend"

# Serve index.html as the default landing page
@app.get("/")
async def root():
    return FileResponse(frontend_dir / "index.html")

# Serve other HTML pages
@app.get("/{page}.html")
async def serve_html_page(page: str):
    file_path = frontend_dir / f"{page}.html"
    if file_path.exists():
        return FileResponse(file_path)
    return FileResponse(frontend_dir / "index.html")

# Serve static files (css, js, images, etc.) - catch-all for non-API routes
@app.middleware("http")
async def serve_static(request: Request, call_next):
    path = request.url.path
    # Skip API routes
    if path.startswith("/api"):
        return await call_next(request)
    
    # Try to find the file in frontend dir
    file_path = frontend_dir / path.lstrip("/")
    if file_path.is_file():
        return FileResponse(file_path)
    
    # Fallback to API or index.html
    return await call_next(request)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
