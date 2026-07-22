from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..utils.dependencies import get_current_active_user
from ..services.analytics_service import get_class_analytics, get_dashboard_summary

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Dict[str, Any]:
    return get_dashboard_summary(db, current_user)


@router.get("/class/{class_id}")
def get_class_analytics_endpoint(
    class_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
    ) -> Dict[str, Any]:
    return get_class_analytics(db, class_id)