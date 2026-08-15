"""Admin-only endpoints — audit logs."""

import math

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.dependencies import require_role
from app.core.constants import UserRole
from app.core.responses import success_response
from app.db.session import get_db
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.common import PaginationParams

router = APIRouter()


@router.get(
    "/audit-logs",
    summary="List audit log entries",
    description="Paginated list of audit log entries. SUPER_ADMIN and MINISTRY only.",
)
async def list_audit_logs(
    pagination: PaginationParams = Depends(),
    _user: User = Depends(require_role(UserRole.SUPER_ADMIN, UserRole.MINISTRY)),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Return paginated audit logs, newest first."""
    skip = (pagination.page - 1) * pagination.size

    count_stmt = select(func.count()).select_from(AuditLog)
    total = (await db.execute(count_stmt)).scalar_one()

    stmt = (
        select(AuditLog, User.full_name)
        .outerjoin(User, AuditLog.user_id == User.id)
        .order_by(AuditLog.created_at.desc())
        .offset(skip)
        .limit(pagination.size)
    )
    rows = (await db.execute(stmt)).all()

    data = [
        {
            "id": str(log.id),
            "user_id": str(log.user_id) if log.user_id else None,
            "user_name": user_name,
            "action": log.action,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "details": log.details,
            "ip_address": log.ip_address,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }
        for log, user_name in rows
    ]

    pages = math.ceil(total / pagination.size) if pagination.size else 1

    return success_response(
        data,
        meta={
            "page": pagination.page,
            "size": pagination.size,
            "total": total,
            "pages": pages,
        },
    )
