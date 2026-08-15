"""Authentication and user management schemas."""

import uuid

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Schema for login endpoint."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class TokenResponse(BaseModel):
    """Schema for token pair response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Schema for token refresh endpoint."""

    refresh_token: str


class PasswordChangeRequest(BaseModel):
    """Schema for password change request."""

    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=128)


class UserProfile(BaseModel):
    """Schema for user profile response."""

    id: uuid.UUID
    email: str
    full_name: str
    role: str
    university_id: uuid.UUID | None = None
    university_name: str | None = None
    is_active: bool

    model_config = {"from_attributes": True}


class CreateUserRequest(BaseModel):
    """Schema for creating a new user."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=200)
    role: str = Field(
        ...,
        pattern=r"^(SUPER_ADMIN|MINISTRY|UNIVERSITY_ADMIN|UNIVERSITY_OPERATOR)$",
    )
    university_id: uuid.UUID | None = None
