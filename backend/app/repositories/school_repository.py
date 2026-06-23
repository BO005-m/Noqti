from sqlalchemy.orm import Session
from .base import BaseRepository
from ..models.school import School


class SchoolRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(School, db)
