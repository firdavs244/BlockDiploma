import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Schema for creating a user."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=500)
    role: str = Field(
        "UNIVERSITY_OPERATOR",
        pattern=r"^(SUPER_ADMIN|MINISTRY|UNIVERSITY_ADMIN|UNIVERSITY_OPERATOR)$",
    )
    university_id: uuid.UUID | None = None


class UserUpdate(BaseModel):
    """Schema for updating a user."""

    full_name: str | None = Field(None, min_length=2, max_length=500)
    role: str | None = Field(
        None,
        pattern=r"^(SUPER_ADMIN|MINISTRY|UNIVERSITY_ADMIN|UNIVERSITY_OPERATOR)$",
    )
    university_id: uuid.UUID | None = None
    is_active: bool | None = None


class UserRead(BaseModel):
    """Schema for reading a user."""

    id: uuid.UUID
    email: str
    full_name: str
    role: str
    university_id: uuid.UUID | None
    is_active: bool
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class UserList(BaseModel):
    """Schema for listing users."""

    id: uuid.UUID
    email: str
    full_name: str
    role: str
    is_active: bool

    model_config = {"from_attributes": True}
