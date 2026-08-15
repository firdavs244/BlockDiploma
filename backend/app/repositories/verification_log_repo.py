from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.verification_log import VerificationLog
from app.repositories.base import BaseRepository


class VerificationLogRepository(BaseRepository[VerificationLog]):
    """Repository for VerificationLog model operations."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(VerificationLog, session)

    async def get_by_diploma_number(
        self, diploma_number: str, *, skip: int = 0, limit: int = 100
    ) -> list[VerificationLog]:
        stmt = (
            select(VerificationLog)
            .where(VerificationLog.diploma_number == diploma_number)
            .order_by(VerificationLog.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_result(
        self, result_value: str, *, skip: int = 0, limit: int = 100
    ) -> list[VerificationLog]:
        stmt = (
            select(VerificationLog)
            .where(VerificationLog.result == result_value)
            .order_by(VerificationLog.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create_log(
        self,
        *,
        diploma_number: str,
        verification_method: str,
        result: str,
        ip_address: str | None = None,
        user_agent: str | None = None,
        details: str | None = None,
    ) -> VerificationLog:
        """Convenience method to create a verification log entry."""
        return await self.create(
            diploma_number=diploma_number,
            verification_method=verification_method,
            result=result,
            ip_address=ip_address,
            user_agent=user_agent,
            details=details,
        )

    async def get_stats(self, days: int = 30) -> dict:
        """Return verification statistics for the last N days."""
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        base = select(func.count()).select_from(VerificationLog).where(
            VerificationLog.created_at >= cutoff
        )
        total_result = await self.session.execute(base)
        total = total_result.scalar_one()

        found_stmt = base.where(VerificationLog.result == "VALID")
        found_result = await self.session.execute(found_stmt)
        found = found_result.scalar_one()

        not_found_stmt = base.where(VerificationLog.result == "NOT_FOUND")
        not_found_result = await self.session.execute(not_found_stmt)
        not_found = not_found_result.scalar_one()

        revoked_stmt = base.where(VerificationLog.result == "REVOKED")
        revoked_result = await self.session.execute(revoked_stmt)
        revoked = revoked_result.scalar_one()

        return {
            "total_checks": total,
            "found_count": found,
            "not_found_count": not_found,
            "revoked_count": revoked,
        }

    async def count_today(self) -> int:
        """Count verification attempts made today."""
        today_start = datetime.now(timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        stmt = (
            select(func.count())
            .select_from(VerificationLog)
            .where(VerificationLog.created_at >= today_start)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()
