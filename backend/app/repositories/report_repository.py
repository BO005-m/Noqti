from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from .base import BaseRepository
from ..models.report import Report


class ReportRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(Report, db)

    def get_by_user_id(self, user_id: UUID) -> List[Report]:
        return self.db.query(Report).filter(Report.user_id == user_id).all()

    def get_by_class_id(self, class_id: UUID) -> List[Report]:
        return self.db.query(Report).filter(Report.class_id == class_id).all()
