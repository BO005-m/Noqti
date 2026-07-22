from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Optional
from uuid import UUID
from ..models.user import Role
import re


class UserBase(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=2)


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[Role] = None


class UserResponse(UserBase):
    id: UUID
    role: Role
    school_id: Optional[UUID] = None
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[UUID] = None
