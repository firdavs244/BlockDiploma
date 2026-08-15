import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class DiplomaCreate(BaseModel):
    """Schema for creating a diploma."""

    diploma_number: str = Field(
        ...,
        pattern=r"^[A-Z]{2}\s\d{7}$",
        description="Format: XX 0000000",
    )
    diploma_serial: str | None = Field(None, max_length=10)
    student_full_name: str = Field(..., min_length=2, max_length=500)
    student_full_name_en: str | None = Field(None, max_length=500)
    student_pin: str | None = Field(None, max_length=14)
    degree: str = Field(..., pattern=r"^(BACHELOR|MASTER|PHD|DSC)$")
    education_form: str = Field(..., pattern=r"^(KUNDUZGI|SIRTQI|KECHKI)$")
    speciality: str | None = Field(None, max_length=500)
    specialization_name: str | None = Field(None, max_length=500)
    faculty: str | None = Field(None, max_length=500)
    graduation_year: int = Field(..., ge=1991, le=2100)
    gpa: str | None = Field(None, max_length=10)
    university_id: uuid.UUID = Field(
        default=uuid.UUID("00000000-0000-0000-0000-000000000000")
    )


class DiplomaUpdate(BaseModel):
    """Schema for updating a diploma."""

    student_full_name: str | None = Field(None, min_length=2, max_length=500)
    student_full_name_en: str | None = Field(None, max_length=500)
    speciality: str | None = Field(None, max_length=500)
    specialization_name: str | None = Field(None, max_length=500)
    faculty: str | None = Field(None, max_length=500)
    gpa: str | None = Field(None, max_length=10)
    status: str | None = Field(None, pattern=r"^(PENDING|ACTIVE|REVOKED|ARCHIVED)$")
    revocation_reason: str | None = None


class DiplomaRead(BaseModel):
    """Schema for reading a diploma."""

    id: uuid.UUID
    diploma_number: str
    diploma_serial: str | None = None
    student_full_name: str
    student_full_name_en: str | None = None
    student_pin: str | None = None
    degree: str
    education_form: str
    speciality: str | None = None
    specialization_name: str | None = None
    faculty: str | None = None
    graduation_year: int
    gpa: str | None = None
    status: str
    university_id: uuid.UUID
    registered_by_id: uuid.UUID
    blockchain_tx_hash: str | None = None
    blockchain_diploma_hash: str | None = None
    ipfs_hash: str | None = None
    revocation_reason: str | None = None
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class DiplomaList(BaseModel):
    """Schema for listing diplomas."""

    id: uuid.UUID
    diploma_number: str
    student_full_name: str
    degree: str
    status: str
    graduation_year: int
    university_id: uuid.UUID

    model_config = {"from_attributes": True}
