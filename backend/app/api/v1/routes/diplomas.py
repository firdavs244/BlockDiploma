"""Diploma management endpoints."""

import json
import uuid

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

from app.api.v1.dependencies import (
    get_current_user,
    get_diploma_service,
    require_role,
)
from app.core.constants import UserRole
from app.core.exceptions import AuthorizationException, NotFoundException
from app.core.responses import paginated_response, success_response
from app.models.user import User
from app.schemas.diploma import DiplomaCreate, DiplomaRead, DiplomaUpdate
from app.services.certificate_service import generate_certificate_pdf
from app.services.diploma_service import DiplomaService

router = APIRouter()


class RevokeRequest(BaseModel):
    """Schema for diploma revocation."""

    reason: str = Field(..., min_length=1, max_length=1000)


class BatchCreateRequest(BaseModel):
    """Schema for batch diploma creation."""

    diplomas: list[DiplomaCreate] = Field(..., min_length=1, max_length=100)


def _check_diploma_access(user: User, diploma) -> None:
    """Raise AuthorizationException if user cannot access the diploma."""
    if user.role in (UserRole.SUPER_ADMIN, UserRole.MINISTRY):
        return
    if user.university_id != diploma.university_id:
        raise AuthorizationException(
            code="ACCESS_DENIED",
            message="You can only access diplomas from your university",
        )


@router.get(
    "",
    summary="List diplomas",
    description="Paginated list. University users see only their own.",
)
async def list_diplomas(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: str | None = Query(None),
    search: str | None = Query(None),
    degree: str | None = Query(None),
    year: int | None = Query(None),
    university_id: uuid.UUID | None = Query(None),
    user: User = Depends(get_current_user),
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Return a paginated list of diplomas with optional filters."""
    skip = (page - 1) * size

    # University users can only see their own university's diplomas
    effective_university_id = university_id
    if user.role in (UserRole.UNIVERSITY_ADMIN, UserRole.UNIVERSITY_OPERATOR):
        effective_university_id = user.university_id

    if search:
        items = await diploma_service._diploma_repo.search(
            search,
            university_id=effective_university_id,
            skip=skip,
            limit=size,
        )
        total = len(items)
    else:
        items, total = await diploma_service.list_diplomas(
            university_id=effective_university_id,
            status=status,
            degree=degree,
            graduation_year=year,
            skip=skip,
            limit=size,
        )
    data = [DiplomaRead.model_validate(d).model_dump(mode="json") for d in items]
    return paginated_response(data, total, page, size)


@router.post(
    "",
    summary="Issue a new diploma",
    description="Requires UNIVERSITY_ADMIN or UNIVERSITY_OPERATOR role.",
    status_code=201,
)
async def create_diploma(
    body: DiplomaCreate,
    user: User = Depends(
        require_role(UserRole.UNIVERSITY_ADMIN, UserRole.UNIVERSITY_OPERATOR)
    ),
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Issue a new diploma (auto-assigned to user's university)."""
    # Override university_id with the user's university
    body_dict = body.model_dump()
    body_dict["university_id"] = user.university_id
    create_data = DiplomaCreate(**body_dict)

    diploma = await diploma_service.issue_diploma(create_data, user.id)
    return success_response(
        DiplomaRead.model_validate(diploma).model_dump(mode="json")
    )


@router.post(
    "/batch",
    summary="Batch create diplomas",
    description="Create multiple diplomas from a JSON object with diplomas array.",
    status_code=201,
)
async def batch_create_diplomas(
    body: BatchCreateRequest,
    user: User = Depends(
        require_role(UserRole.UNIVERSITY_ADMIN, UserRole.UNIVERSITY_OPERATOR)
    ),
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Create multiple diplomas. Skips invalid ones and returns summary."""
    created = 0
    skipped = 0
    errors: list[dict[str, str | int]] = []

    for idx, item in enumerate(body.diplomas):
        try:
            body_dict = item.model_dump()
            body_dict["university_id"] = user.university_id
            create_data = DiplomaCreate(**body_dict)
            await diploma_service.issue_diploma(create_data, user.id)
            created += 1
        except Exception as exc:
            skipped += 1
            errors.append({
                "index": idx,
                "diploma_number": item.diploma_number,
                "error": str(exc),
            })

    return success_response({
        "total": len(body.diplomas),
        "created": created,
        "skipped": skipped,
        "errors": errors,
    })


@router.get(
    "/export/json",
    summary="Export diplomas as JSON",
    description="Download all diplomas for the user's university.",
)
async def export_diplomas(
    university_id: uuid.UUID | None = Query(None),
    user: User = Depends(get_current_user),
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> JSONResponse:
    """Export diplomas as a JSON download."""
    effective_university_id = university_id
    if user.role in (UserRole.UNIVERSITY_ADMIN, UserRole.UNIVERSITY_OPERATOR):
        effective_university_id = user.university_id

    items, _ = await diploma_service.list_diplomas(
        university_id=effective_university_id, skip=0, limit=10000
    )
    data = [
        DiplomaRead.model_validate(d).model_dump(mode="json") for d in items
    ]
    return JSONResponse(
        content=data,
        headers={
            "Content-Disposition": "attachment; filename=diplomas_export.json"
        },
    )


@router.get(
    "/{diploma_id}",
    summary="Get diploma details",
    description="Authenticated users with proper access.",
)
async def get_diploma(
    diploma_id: uuid.UUID,
    user: User = Depends(get_current_user),
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Return a single diploma's details."""
    diploma = await diploma_service.get_diploma(diploma_id)
    if diploma is None:
        raise NotFoundException(
            code="DIPLOMA_NOT_FOUND",
            message="Diploma not found",
        )
    _check_diploma_access(user, diploma)
    return success_response(
        DiplomaRead.model_validate(diploma).model_dump(mode="json")
    )


@router.patch(
    "/{diploma_id}",
    summary="Update a diploma",
    description="Only the diploma's university can update it.",
)
async def update_diploma(
    diploma_id: uuid.UUID,
    body: DiplomaUpdate,
    user: User = Depends(
        require_role(UserRole.UNIVERSITY_ADMIN, UserRole.UNIVERSITY_OPERATOR)
    ),
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Update diploma fields."""
    diploma = await diploma_service.get_diploma(diploma_id)
    if diploma is None:
        raise NotFoundException(
            code="DIPLOMA_NOT_FOUND",
            message="Diploma not found",
        )
    if user.university_id != diploma.university_id:
        raise AuthorizationException(
            code="ACCESS_DENIED",
            message="You can only update diplomas from your university",
        )
    updated = await diploma_service.update_diploma(diploma_id, body, user.id)
    return success_response(
        DiplomaRead.model_validate(updated).model_dump(mode="json")
    )


@router.post(
    "/{diploma_id}/revoke",
    summary="Revoke a diploma",
    description="UNIVERSITY_ADMIN (own), MINISTRY, or SUPER_ADMIN can revoke.",
)
async def revoke_diploma(
    diploma_id: uuid.UUID,
    body: RevokeRequest,
    user: User = Depends(get_current_user),
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Revoke a diploma with a reason."""
    diploma = await diploma_service.get_diploma(diploma_id)
    if diploma is None:
        raise NotFoundException(
            code="DIPLOMA_NOT_FOUND",
            message="Diploma not found",
        )

    # Access control for revocation
    if user.role == UserRole.UNIVERSITY_OPERATOR:
        raise AuthorizationException(
            code="INSUFFICIENT_ROLE",
            message="Operators cannot revoke diplomas",
        )
    if user.role == UserRole.UNIVERSITY_ADMIN:
        if user.university_id != diploma.university_id:
            raise AuthorizationException(
                code="ACCESS_DENIED",
                message="You can only revoke diplomas from your university",
            )

    revoked = await diploma_service.revoke_diploma(
        diploma_id, body.reason, user.id
    )
    return success_response(
        DiplomaRead.model_validate(revoked).model_dump(mode="json")
    )


@router.get(
    "/{diploma_id}/certificate",
    summary="Download PDF certificate",
    description="Generate and download PDF certificate with QR code.",
)
async def download_certificate(
    diploma_id: uuid.UUID,
    user: User = Depends(get_current_user),
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> Response:
    """Generate and return a PDF certificate for the diploma."""
    diploma = await diploma_service.get_diploma(diploma_id)
    if diploma is None:
        raise NotFoundException(
            code="DIPLOMA_NOT_FOUND",
            message="Diploma not found",
        )
    _check_diploma_access(user, diploma)
    pdf_bytes = generate_certificate_pdf(diploma)
    filename = f"certificate_{diploma.diploma_number.replace(' ', '_')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get(
    "/{diploma_id}/history",
    summary="Get diploma version history",
    description="Returns all versions of the diploma.",
)
async def get_diploma_history(
    diploma_id: uuid.UUID,
    user: User = Depends(get_current_user),
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Return version history for a diploma."""
    diploma = await diploma_service.get_diploma(diploma_id)
    if diploma is None:
        raise NotFoundException(
            code="DIPLOMA_NOT_FOUND",
            message="Diploma not found",
        )
    _check_diploma_access(user, diploma)
    versions = await diploma_service.get_diploma_history(diploma_id)
    data = [
        {
            "id": str(v.id),
            "version_number": v.version_number,
            "data_snapshot": v.data_snapshot,
            "change_reason": v.change_reason,
            "changed_by_id": str(v.changed_by_id) if v.changed_by_id else None,
            "created_at": v.created_at.isoformat() if v.created_at else None,
        }
        for v in versions
    ]
    return success_response(data)


@router.get(
    "/{diploma_id}/qr",
    summary="Get QR code data for a diploma",
    description="Returns verification URL and hash for QR generation.",
)
async def get_diploma_qr(
    diploma_id: uuid.UUID,
    user: User = Depends(get_current_user),
    diploma_service: DiplomaService = Depends(get_diploma_service),
) -> dict:
    """Return data needed to generate a QR code for diploma verification."""
    diploma = await diploma_service.get_diploma(diploma_id)
    if diploma is None:
        raise NotFoundException(
            code="DIPLOMA_NOT_FOUND",
            message="Diploma not found",
        )
    _check_diploma_access(user, diploma)
    hash_hex = diploma.blockchain_diploma_hash or ""
    return success_response({
        "verification_url": f"https://blockdiploma.uz/verify/{hash_hex}",
        "diploma_hash": hash_hex,
        "diploma_number": diploma.diploma_number,
    })
