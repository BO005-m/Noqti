from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from .base import BaseRepository
from ..models.student import Student


class StudentRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(Student, db)

    def get_by_class_id(self, class_id: UUID) -> List[Student]:
        return self.db.query(Student).filter(Student.class_id == class_id).all()
