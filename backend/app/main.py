from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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


@app.get("/")
async def root():
    return {"message": "Noqti API - من الصورة إلى التقرير"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
