"""Verification request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.diploma import DiplomaRead


class VerifyByNumberRequest(BaseModel):
    """Schema for verifying a diploma by number and university code."""

    diploma_number: str = Field(
        ...,
        pattern=r"^[A-Z]{2}\s\d{7}$",
        description="Diploma number in format 'XX 0000000'",
        json_schema_extra={"example": "AA 0012345"},
    )
    university_code: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="University code, e.g., BUXDU",
        json_schema_extra={"example": "BUXDU"},
    )


class VerifyByHashRequest(BaseModel):
    """Schema for verifying a diploma by its blockchain hash."""

    diploma_hash: str = Field(
        ...,
        pattern=r"^0x[a-fA-F0-9]{64}$",
        description="Diploma hash in hex format",
    )


class BlockchainInfo(BaseModel):
    """Blockchain verification details."""

    tx_hash: str | None = None
    issued_at: datetime | None = None
    ipfs_hash: str | None = None
    version: int | None = None


class VerificationResponse(BaseModel):
    """Schema for verification result."""

    found: bool
    is_revoked: bool = False
    diploma: DiplomaRead | None = None
    blockchain: BlockchainInfo | None = None
    verified_at: datetime
