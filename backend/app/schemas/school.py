from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID


class SchoolBase(BaseModel):
    name: str
    address: Optional[str] = None
    city: Optional[str] = None


class SchoolCreate(SchoolBase):
    pass


class SchoolUpdate(SchoolBase):
    name: Optional[str] = None


class SchoolResponse(SchoolBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
