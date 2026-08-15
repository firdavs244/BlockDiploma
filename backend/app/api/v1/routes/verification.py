"""Public verification endpoints — no authentication required."""

from fastapi import APIRouter, Depends, Request

from app.api.v1.dependencies import get_diploma_service
from app.core.responses import success_response
from app.schemas.diploma import DiplomaRead
from app.schemas.verification import (
    BlockchainInfo,
    VerificationResponse,
    VerifyByHashRequest,
    VerifyByNumberRequest,
)
from app.services.diploma_service import DiplomaService

router = APIRouter()


def _get_client_ip(request: Request) -> str | None:
    """Extract client IP from request headers or connection."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else None


def _build_verification_response(result: dict) -> dict:
    """Convert service result dict to VerificationResponse."""
    diploma_data = None
    if result.get("diploma"):
        diploma_data = DiplomaRead.model_validate(result["diploma"])

    blockchain_info = None
    if result.get("blockchain"):
        blockchain_info = BlockchainInfo(**result["blockchain"])

    resp = VerificationResponse(
        found=result["found"],
        is_revoked=result.get("is_revoked", False),
        diploma=diploma_data,
        blockchain=blockchain_info,
        verified_at=result["verified_at"],
    )
    return success_response(resp.model_dump(mode="json"))


@router.post(
    "/by-number",
    summary="Verify diploma by number and university code",
    description="Public endpoint. Rate limited: 30 req/min.",
)
async def verify_by_number(
    body: VerifyByNumberRequest,
    request: Request,
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Verify a diploma by its number and university code."""
    result = await diploma_service.verify_diploma(
        diploma_number=body.diploma_number,
        university_code=body.university_code,
        ip_address=_get_client_ip(request),
        user_agent=request.headers.get("User-Agent"),
    )
    return _build_verification_response(result)


@router.post(
    "/by-hash",
    summary="Verify diploma by blockchain hash",
    description="Public endpoint. Rate limited: 30 req/min.",
)
async def verify_by_hash(
    body: VerifyByHashRequest,
    request: Request,
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Verify a diploma by its blockchain hash."""
    result = await diploma_service.verify_by_hash(
        diploma_hash_hex=body.diploma_hash,
        ip_address=_get_client_ip(request),
        user_agent=request.headers.get("User-Agent"),
    )
    return _build_verification_response(result)


@router.get(
    "/{diploma_hash_hex}",
    summary="Verify diploma by hash (QR code URL)",
    description="Public endpoint used by QR codes.",
)
async def verify_by_hash_url(
    diploma_hash_hex: str,
    request: Request,
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Verify a diploma from the QR code URL."""
    result = await diploma_service.verify_by_hash(
        diploma_hash_hex=diploma_hash_hex,
        ip_address=_get_client_ip(request),
        user_agent=request.headers.get("User-Agent"),
    )
    return _build_verification_response(result)
