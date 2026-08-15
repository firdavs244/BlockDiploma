"""Statistics aggregation service."""

import uuid

from app.repositories.diploma_repo import DiplomaRepository
from app.repositories.university_repo import UniversityRepository
from app.repositories.user_repo import UserRepository
from app.repositories.verification_log_repo import VerificationLogRepository


class StatsService:
    """Service for computing platform statistics."""

    def __init__(
        self,
        diploma_repo: DiplomaRepository,
        university_repo: UniversityRepository,
        verification_repo: VerificationLogRepository,
        user_repo: UserRepository,
    ) -> None:
        """Initialize with required repositories."""
        self._diploma_repo = diploma_repo
        self._university_repo = university_repo
        self._verification_repo = verification_repo
        self._user_repo = user_repo

    async def get_public_stats(self) -> dict:
        """Statistics visible to anyone without authentication.

        Returns:
            Dict with total_diplomas, total_universities, total_verifications_today.
        """
        return {
            "total_diplomas": await self._diploma_repo.count(),
            "total_universities": await self._university_repo.count(),
            "total_verifications_today": await self._verification_repo.count_today(),
        }

    async def get_admin_stats(self) -> dict:
        """Detailed statistics for administrators.

        Returns:
            Dict with counts, breakdowns, and verification stats.
        """
        verification_stats = await self._verification_repo.get_stats(days=30)
        return {
            "total_diplomas": await self._diploma_repo.count(),
            "total_universities": await self._university_repo.count(),
            "total_users": await self._user_repo.count(),
            "diplomas_by_status": {
                "active": await self._diploma_repo.count_by_status("ACTIVE"),
                "pending": await self._diploma_repo.count_by_status("PENDING"),
                "revoked": await self._diploma_repo.count_by_status("REVOKED"),
            },
            "verifications": verification_stats,
        }

    async def get_university_stats(self, university_id: uuid.UUID) -> dict:
        """Statistics for a specific university.

        Args:
            university_id: UUID of the university.

        Returns:
            Dict with total_diplomas and diplomas_by_status for the university.
        """
        return {
            "total_diplomas": await self._diploma_repo.count_by_university(
                university_id
            ),
            "diplomas_by_status": {
                "active": await self._diploma_repo.count_by_university_and_status(
                    university_id, "ACTIVE"
                ),
                "pending": await self._diploma_repo.count_by_university_and_status(
                    university_id, "PENDING"
                ),
                "revoked": await self._diploma_repo.count_by_university_and_status(
                    university_id, "REVOKED"
                ),
            },
        }
