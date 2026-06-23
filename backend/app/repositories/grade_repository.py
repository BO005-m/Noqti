from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from .base import BaseRepository
from ..models.grade import Grade


class GradeRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(Grade, db)

    def get_by_grade_sheet_id(self, grade_sheet_id: UUID) -> List[Grade]:
        return self.db.query(Grade).filter(Grade.grade_sheet_id == grade_sheet_id).all()
