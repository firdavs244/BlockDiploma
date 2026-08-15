import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.diploma import Diploma, DiplomaStatus
from app.repositories.base import BaseRepository
from app.utils.transliterate import get_transliterated_variants


class DiplomaRepository(BaseRepository[Diploma]):
    """Repository for Diploma model operations."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Diploma, session)

    async def get_by_number_and_university(
        self, diploma_number: str, university_id: uuid.UUID
    ) -> Diploma | None:
        stmt = select(Diploma).where(
            Diploma.diploma_number == diploma_number,
            Diploma.university_id == university_id,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_student_pin(self, student_pin: str) -> list[Diploma]:
        stmt = select(Diploma).where(Diploma.student_pin == student_pin)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_university(
        self,
        university_id: uuid.UUID,
        *,
        skip: int = 0,
        limit: int = 100,
        degree: str | None = None,
        graduation_year: int | None = None,
        faculty: str | None = None,
        status: str | None = None,
    ) -> list[Diploma]:
        stmt = select(Diploma).where(Diploma.university_id == university_id)
        if degree:
            stmt = stmt.where(Diploma.degree == degree)
        if graduation_year:
            stmt = stmt.where(Diploma.graduation_year == graduation_year)
        if faculty:
            stmt = stmt.where(Diploma.faculty.ilike(f"%{faculty}%"))
        if status:
            stmt = stmt.where(Diploma.status == status)
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_status(
        self, status: DiplomaStatus, *, skip: int = 0, limit: int = 100
    ) -> list[Diploma]:
        stmt = (
            select(Diploma)
            .where(Diploma.status == status)
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_blockchain_hash(self, diploma_hash: str) -> Diploma | None:
        stmt = select(Diploma).where(Diploma.blockchain_diploma_hash == diploma_hash)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def count_by_university(self, university_id: uuid.UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(Diploma)
            .where(Diploma.university_id == university_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def count_by_status(self, status: DiplomaStatus) -> int:
        stmt = (
            select(func.count())
            .select_from(Diploma)
            .where(Diploma.status == status)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def count_by_university_and_status(
        self, university_id: uuid.UUID, status: str
    ) -> int:
        """Count diplomas for a university filtered by status."""
        stmt = (
            select(func.count())
            .select_from(Diploma)
            .where(
                Diploma.university_id == university_id,
                Diploma.status == status,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def search_by_student_name(
        self, name: str, *, skip: int = 0, limit: int = 100
    ) -> list[Diploma]:
        """Search diplomas by student name (case-insensitive partial match with transliteration)."""
        variants = get_transliterated_variants(name)
        conditions = [Diploma.student_full_name.ilike(f"%{v}%") for v in variants]
        stmt = (
            select(Diploma)
            .where(or_(*conditions))
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def search(
        self,
        query: str,
        university_id: uuid.UUID | None = None,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Diploma]:
        """Search by student name or diploma number, optionally within a university."""
        variants = get_transliterated_variants(query)
        name_conditions = [Diploma.student_full_name.ilike(f"%{v}%") for v in variants]
        number_conditions = [Diploma.diploma_number.ilike(f"%{v}%") for v in variants]
        stmt = select(Diploma).where(or_(*name_conditions, *number_conditions))
        if university_id is not None:
            stmt = stmt.where(Diploma.university_id == university_id)
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_diploma_number(
        self, number: str, university_id: uuid.UUID
    ) -> Diploma | None:
        """Find by diploma number within a specific university. Alias for get_by_number_and_university."""
        return await self.get_by_number_and_university(number, university_id)
