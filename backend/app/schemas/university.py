import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UniversityCreate(BaseModel):
    """Schema for creating a university."""

    name: str = Field(..., min_length=2, max_length=500)
    code: str = Field(..., min_length=2, max_length=20, pattern=r"^[A-Z0-9_]+$")
    address: str | None = None
    phone: str | None = Field(None, max_length=50)
    email: EmailStr | None = None
    website: str | None = Field(None, max_length=500)
    logo_url: str | None = Field(None, max_length=1000)


class UniversityUpdate(BaseModel):
    """Schema for updating a university."""

    name: str | None = Field(None, min_length=2, max_length=500)
    address: str | None = None
    phone: str | None = Field(None, max_length=50)
    email: EmailStr | None = None
    website: str | None = Field(None, max_length=500)
    logo_url: str | None = Field(None, max_length=1000)
    is_active: bool | None = None


class UniversityRead(BaseModel):
    """Schema for reading a university."""

    id: uuid.UUID
    name: str
    code: str
    address: str | None
    phone: str | None
    email: str | None
    website: str | None
    logo_url: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class UniversityList(BaseModel):
    """Schema for listing universities."""

    id: uuid.UUID
    name: str
    code: str
    is_active: bool

    model_config = {"from_attributes": True}
