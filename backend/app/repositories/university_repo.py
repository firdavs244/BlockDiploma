import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.models.university import University
from app.repositories.base import BaseRepository


class UniversityRepository(BaseRepository[University]):
    """Repository for University model operations."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(University, session)

    async def get_by_code(self, code: str) -> University | None:
        """Find university by unique code."""
        stmt = select(University).where(University.code == code)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_code_or_raise(self, code: str) -> University:
        """Get university by code, raise NotFoundException if not found."""
        university = await self.get_by_code(code)
        if university is None:
            raise NotFoundException(
                code="UNIVERSITY_NOT_FOUND",
                message=f"University with code '{code}' not found",
            )
        return university

    async def get_by_wallet_address(self, wallet_address: str) -> University | None:
        """Find university by blockchain wallet address."""
        stmt = select(University).where(University.wallet_address == wallet_address)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_active(self, *, skip: int = 0, limit: int = 100) -> list[University]:
        """Return all active universities."""
        stmt = (
            select(University)
            .where(University.is_active.is_(True))
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def search(
        self, query: str, *, skip: int = 0, limit: int = 100
    ) -> list[University]:
        """Search universities by name (case-insensitive, partial match)."""
        stmt = (
            select(University)
            .where(University.name.ilike(f"%{query}%"))
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def search_by_name(
        self, name: str, *, skip: int = 0, limit: int = 100
    ) -> list[University]:
        """Search by name. Alias for search()."""
        return await self.search(name, skip=skip, limit=limit)

    async def deactivate(self, university_id: uuid.UUID) -> University | None:
        """Deactivate a university."""
        return await self.update(university_id, is_active=False)
