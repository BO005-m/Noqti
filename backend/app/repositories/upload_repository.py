from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from .base import BaseRepository
from ..models.upload import Upload


class UploadRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(Upload, db)

    def get_by_user_id(self, user_id: UUID) -> List[Upload]:
        return self.db.query(Upload).filter(Upload.user_id == user_id).all()
