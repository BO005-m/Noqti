from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID


class ClassBase(BaseModel):
    name: str
    academic_year: Optional[str] = None
    level: Optional[str] = None


class ClassCreate(ClassBase):
    pass


class ClassUpdate(ClassBase):
    name: Optional[str] = None
    academic_year: Optional[str] = None
    level: Optional[str] = None


class ClassResponse(ClassBase):
    id: UUID
    school_id: UUID
    teacher_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
