from .auth import router as auth_router
from .users import router as users_router
from .schools import router as schools_router
from .classes import router as classes_router
from .students import router as students_router
from .grade_sheets import router as grade_sheets_router
from .grades import router as grades_router
from .analytics import router as analytics_router
from .reports import router as reports_router
from .uploads import router as uploads_router

__all__ = [
    "auth_router",
    "users_router",
    "schools_router",
    "classes_router",
    "students_router",
    "grade_sheets_router",
    "grades_router",
    "analytics_router",
    "reports_router",
    "uploads_router"
]
