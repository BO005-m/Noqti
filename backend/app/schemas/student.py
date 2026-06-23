from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID


class StudentBase(BaseModel):
    name: str


class StudentCreate(StudentBase):
    class_id: UUID


class StudentUpdate(StudentBase):
    name: Optional[str] = None


class StudentResponse(StudentBase):
    id: UUID
    class_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
