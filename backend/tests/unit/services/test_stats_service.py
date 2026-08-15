"""Unit tests for StatsService."""

import uuid
from unittest.mock import AsyncMock

import pytest

from app.services.stats_service import StatsService


def _make_service():
    """Create StatsService with mock repos."""
    diploma_repo = AsyncMock()
    university_repo = AsyncMock()
    verification_repo = AsyncMock()
    user_repo = AsyncMock()

    diploma_repo.count.return_value = 150
    university_repo.count.return_value = 10
    verification_repo.count_today.return_value = 42
    user_repo.count.return_value = 25
    diploma_repo.count_by_status.side_effect = lambda s: {"ACTIVE": 100, "PENDING": 30, "REVOKED": 20}.get(s, 0)
    diploma_repo.count_by_university.return_value = 50
    diploma_repo.count_by_university_and_status.side_effect = (
        lambda uid, s: {"ACTIVE": 35, "PENDING": 10, "REVOKED": 5}.get(s, 0)
    )
    verification_repo.get_stats.return_value = {
        "total_checks": 500, "found_count": 400,
        "not_found_count": 80, "revoked_count": 20,
    }

    return StatsService(
        diploma_repo=diploma_repo,
        university_repo=university_repo,
        verification_repo=verification_repo,
        user_repo=user_repo,
    )


@pytest.mark.asyncio
async def test_get_public_stats():
    """Public stats returns correct counts."""
    service = _make_service()
    result = await service.get_public_stats()
    assert result["total_diplomas"] == 150
    assert result["total_universities"] == 10
    assert result["total_verifications_today"] == 42


@pytest.mark.asyncio
async def test_get_admin_stats():
    """Admin stats returns detailed breakdown."""
    service = _make_service()
    result = await service.get_admin_stats()
    assert result["total_diplomas"] == 150
    assert result["total_universities"] == 10
    assert result["total_users"] == 25
    assert result["diplomas_by_status"]["active"] == 100
    assert result["diplomas_by_status"]["pending"] == 30
    assert result["diplomas_by_status"]["revoked"] == 20
    assert "verifications" in result


@pytest.mark.asyncio
async def test_get_university_stats():
    """University stats returns university-specific data."""
    service = _make_service()
    uid = uuid.uuid4()
    result = await service.get_university_stats(uid)
    assert result["total_diplomas"] == 50
    assert result["diplomas_by_status"]["active"] == 35
    assert result["diplomas_by_status"]["pending"] == 10
    assert result["diplomas_by_status"]["revoked"] == 5
