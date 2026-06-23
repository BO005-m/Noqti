from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID


class UploadBase(BaseModel):
    file_name: str
    file_path: str
    file_size: Optional[str] = None
    mime_type: Optional[str] = None


class UploadCreate(UploadBase):
    user_id: UUID


class UploadUpdate(BaseModel):
    file_name: Optional[str] = None
    file_path: Optional[str] = None
    file_size: Optional[str] = None
    mime_type: Optional[str] = None


class UploadResponse(UploadBase):
    id: UUID
    user_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
