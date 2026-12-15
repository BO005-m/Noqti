from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID
from ..models.grade_sheet import GradeSheetStatus


class GradeSheetBase(BaseModel):
    class_id: UUID


class GradeSheetCreate(GradeSheetBase):
    pass


class GradeSheetUpdate(BaseModel):
    status: Optional[GradeSheetStatus] = None
    extracted_data: Optional[Dict[str, Any]] = None


class GradeSheetResponse(GradeSheetBase):
    id: UUID
    uploaded_by: UUID
    image_url: str
    status: GradeSheetStatus
    extracted_data: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class GradeSheetListItem(BaseModel):
    id: UUID
    class_id: UUID
    class_name: str
    uploaded_by: UUID
    image_url: str
    status: GradeSheetStatus
    exam_count: int
    created_at: datetime
