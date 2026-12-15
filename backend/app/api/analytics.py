from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..utils.dependencies import get_current_active_user, get_authorized_class
from ..services.analytics_service import get_dashboard_summary, get_class_analytics_detailed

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
    get_authorized_class(class_id, current_user, db)
    return get_class_analytics_detailed(db, class_id)