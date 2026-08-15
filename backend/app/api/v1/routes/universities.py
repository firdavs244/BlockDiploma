"""University management endpoints."""

import uuid

from fastapi import APIRouter, Depends, Query

from app.api.v1.dependencies import (
    get_current_user,
    get_university_service,
    require_role,
)
from app.core.constants import UserRole
from app.core.exceptions import AuthorizationException, NotFoundException
from app.core.responses import paginated_response, success_response
from app.models.user import User
from app.schemas.university import UniversityCreate, UniversityRead, UniversityUpdate
from app.services.university_service import UniversityService

router = APIRouter()


@router.get(
    "",
    summary="List universities",
    description="Paginated list of universities. Requires SUPER_ADMIN or MINISTRY role.",
)
async def list_universities(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    active_only: bool = Query(False),
    search: str | None = Query(None),
    _user: User = Depends(require_role(UserRole.SUPER_ADMIN, UserRole.MINISTRY)),
    university_service: UniversityService = Depends(get_university_service),
) -> dict:
    """Return a paginated list of universities."""
    skip = (page - 1) * size
    if search:
        items = await university_service._university_repo.search(
            search, skip=skip, limit=size
        )
        total = len(items)
    else:
        items, total = await university_service.list_universities(
            skip=skip, limit=size, active_only=active_only
        )
    data = [UniversityRead.model_validate(u).model_dump(mode="json") for u in items]
    return paginated_response(data, total, page, size)


@router.post(
    "",
    summary="Register a new university",
    description="Requires MINISTRY or SUPER_ADMIN role.",
    status_code=201,
)
async def create_university(
    body: UniversityCreate,
    user: User = Depends(require_role(UserRole.SUPER_ADMIN, UserRole.MINISTRY)),
    university_service: UniversityService = Depends(get_university_service),
) -> dict:
    """Register a new university."""
    university = await university_service.register_university(body, user.id)
    return success_response(
        UniversityRead.model_validate(university).model_dump(mode="json")
    )


@router.get(
    "/{university_id}",
    summary="Get university details",
    description="Authenticated users can view. University users can only see own.",
)
async def get_university(
    university_id: uuid.UUID,
    user: User = Depends(get_current_user),
    university_service: UniversityService = Depends(get_university_service),
) -> dict:
    """Return a single university's details."""
    # Access: university users can only view their own
    if user.role in (UserRole.UNIVERSITY_ADMIN, UserRole.UNIVERSITY_OPERATOR):
        if user.university_id != university_id:
            raise AuthorizationException(
                code="ACCESS_DENIED",
                message="You can only view your own university",
            )

    university = await university_service.get_university(university_id)
    if university is None:
        raise NotFoundException(
            code="UNIVERSITY_NOT_FOUND",
            message="University not found",
        )
    return success_response(
        UniversityRead.model_validate(university).model_dump(mode="json")
    )


@router.patch(
    "/{university_id}",
    summary="Update university",
    description="Requires MINISTRY or SUPER_ADMIN role.",
)
async def update_university(
    university_id: uuid.UUID,
    body: UniversityUpdate,
    user: User = Depends(require_role(UserRole.SUPER_ADMIN, UserRole.MINISTRY)),
    university_service: UniversityService = Depends(get_university_service),
) -> dict:
    """Update university fields (name, address, phone, etc.)."""
    university = await university_service.get_university(university_id)
    if university is None:
        raise NotFoundException(
            code="UNIVERSITY_NOT_FOUND",
            message="University not found",
        )
    changes = body.model_dump(exclude_unset=True)
    # Prevent changing is_active via PATCH (use deactivate/reactivate)
    changes.pop("is_active", None)
    if changes:
        updated = await university_service._university_repo.update(
            university_id, **changes
        )
    else:
        updated = university
    return success_response(
        UniversityRead.model_validate(updated).model_dump(mode="json")
    )


@router.post(
    "/{university_id}/deactivate",
    summary="Deactivate a university",
    description="Requires MINISTRY or SUPER_ADMIN role.",
)
async def deactivate_university(
    university_id: uuid.UUID,
    user: User = Depends(require_role(UserRole.SUPER_ADMIN, UserRole.MINISTRY)),
    university_service: UniversityService = Depends(get_university_service),
) -> dict:
    """Deactivate a university."""
    university = await university_service.deactivate_university(
        university_id, user.id
    )
    return success_response(
        UniversityRead.model_validate(university).model_dump(mode="json")
    )


@router.post(
    "/{university_id}/reactivate",
    summary="Reactivate a university",
    description="Requires MINISTRY or SUPER_ADMIN role.",
)
async def reactivate_university(
    university_id: uuid.UUID,
    user: User = Depends(require_role(UserRole.SUPER_ADMIN, UserRole.MINISTRY)),
    university_service: UniversityService = Depends(get_university_service),
) -> dict:
    """Reactivate a previously deactivated university."""
    university = await university_service.reactivate_university(
        university_id, user.id
    )
    return success_response(
        UniversityRead.model_validate(university).model_dump(mode="json")
    )
