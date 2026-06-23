from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from .base import BaseRepository
from ..models.grade_sheet import GradeSheet


class GradeSheetRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(GradeSheet, db)

    def get_by_class_id(self, class_id: UUID) -> List[GradeSheet]:
        return self.db.query(GradeSheet).filter(GradeSheet.class_id == class_id).all()
