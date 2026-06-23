from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID


class ReportBase(BaseModel):
    title: str
    file_path: str
    file_type: str = "pdf"


class ReportCreate(ReportBase):
    user_id: UUID
    class_id: UUID


class ReportUpdate(BaseModel):
    title: Optional[str] = None
    file_path: Optional[str] = None
    file_type: Optional[str] = None


class ReportResponse(ReportBase):
    id: UUID
    user_id: UUID
    class_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
