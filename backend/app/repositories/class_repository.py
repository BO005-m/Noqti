from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from .base import BaseRepository
from ..models.class_ import Class


class ClassRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(Class, db)

    def get_by_school_id(self, school_id: UUID) -> List[Class]:
        return self.db.query(Class).filter(Class.school_id == school_id).all()
