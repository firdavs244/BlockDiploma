import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for User model operations."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(User, session)

    async def get_by_email(self, email: str) -> User | None:
        """Find user by email address."""
        stmt = select(User).where(User.email == email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_role(
        self, role: str | UserRole, *, skip: int = 0, limit: int = 100
    ) -> list[User]:
        """Get users filtered by role."""
        stmt = (
            select(User)
            .where(User.role == role)
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_active(self, *, skip: int = 0, limit: int = 100) -> list[User]:
        """Get all active users."""
        stmt = (
            select(User)
            .where(User.is_active.is_(True))
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_university(
        self, university_id: uuid.UUID, *, skip: int = 0, limit: int = 100
    ) -> list[User]:
        """Get users belonging to a specific university."""
        stmt = (
            select(User)
            .where(User.university_id == university_id)
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_university_id(
        self, university_id: uuid.UUID, *, skip: int = 0, limit: int = 100
    ) -> list[User]:
        """Alias for get_by_university."""
        return await self.get_by_university(university_id, skip=skip, limit=limit)
