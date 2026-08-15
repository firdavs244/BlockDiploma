"""Statistics endpoints — public and admin."""

import uuid

from fastapi import APIRouter, Depends

from app.api.v1.dependencies import (
    get_current_user,
    get_stats_service,
    require_role,
)
from app.core.constants import UserRole
from app.core.exceptions import AuthorizationException
from app.core.responses import success_response
from app.models.user import User
from app.services.stats_service import StatsService

router = APIRouter()


@router.get(
    "/public",
    summary="Public platform statistics",
    description="No authentication required. Rate limited.",
)
async def get_public_stats(
    stats_service: StatsService = Depends(get_stats_service),
) -> dict:
    """Return public statistics (diploma count, university count, etc.)."""
    data = await stats_service.get_public_stats()
    return success_response(data)


@router.get(
    "/admin",
    summary="Detailed admin statistics",
    description="Requires SUPER_ADMIN or MINISTRY role.",
)
async def get_admin_stats(
    _user: User = Depends(require_role(UserRole.SUPER_ADMIN, UserRole.MINISTRY)),
    stats_service: StatsService = Depends(get_stats_service),
) -> dict:
    """Return detailed statistics for administrators."""
    data = await stats_service.get_admin_stats()
    return success_response(data)


@router.get(
    "/university/{university_id}",
    summary="University-specific statistics",
    description="Authenticated users. University users can only view own.",
)
async def get_university_stats(
    university_id: uuid.UUID,
    user: User = Depends(get_current_user),
    stats_service: StatsService = Depends(get_stats_service),
) -> dict:
    """Return statistics for a specific university."""
    if user.role in (UserRole.UNIVERSITY_ADMIN, UserRole.UNIVERSITY_OPERATOR):
        if user.university_id != university_id:
            raise AuthorizationException(
                code="ACCESS_DENIED",
                message="You can only view stats for your own university",
            )
    data = await stats_service.get_university_stats(university_id)
    return success_response(data)
