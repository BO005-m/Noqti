from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID


class GradeBase(BaseModel):
    subject: str
    score: float
    max_score: float


class GradeCreate(GradeBase):
    student_id: UUID
    grade_sheet_id: UUID


class GradeUpdate(BaseModel):
    subject: Optional[str] = None
    score: Optional[float] = None
    max_score: Optional[float] = None


class GradeResponse(GradeBase):
    id: UUID
    student_id: UUID
    grade_sheet_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
