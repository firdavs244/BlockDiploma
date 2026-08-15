"""Tests for VerificationLogRepository."""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.verification_log_repo import VerificationLogRepository


@pytest_asyncio.fixture
async def vlog_repo(db_session: AsyncSession) -> VerificationLogRepository:
    return VerificationLogRepository(db_session)


@pytest.mark.asyncio
async def test_create_log(vlog_repo):
    log = await vlog_repo.create_log(
        diploma_number="AA 1234567",
        verification_method="BLOCKCHAIN",
        result="VALID",
        ip_address="127.0.0.1",
    )
    assert log.id is not None
    assert log.diploma_number == "AA 1234567"
    assert log.result == "VALID"


@pytest.mark.asyncio
async def test_get_by_diploma_number(vlog_repo):
    await vlog_repo.create_log(
        diploma_number="BB 1111111", verification_method="DB", result="VALID"
    )
    await vlog_repo.create_log(
        diploma_number="BB 1111111", verification_method="BLOCKCHAIN", result="VALID"
    )
    await vlog_repo.create_log(
        diploma_number="CC 2222222", verification_method="DB", result="NOT_FOUND"
    )
    logs = await vlog_repo.get_by_diploma_number("BB 1111111")
    assert len(logs) == 2


@pytest.mark.asyncio
async def test_get_by_result(vlog_repo):
    await vlog_repo.create_log(
        diploma_number="DD 1111111", verification_method="DB", result="VALID"
    )
    await vlog_repo.create_log(
        diploma_number="EE 2222222", verification_method="DB", result="NOT_FOUND"
    )
    await vlog_repo.create_log(
        diploma_number="FF 3333333", verification_method="DB", result="VALID"
    )
    valid_logs = await vlog_repo.get_by_result("VALID")
    assert len(valid_logs) == 2


@pytest.mark.asyncio
async def test_create_log_with_details(vlog_repo):
    log = await vlog_repo.create_log(
        diploma_number="GG 1234567",
        verification_method="BLOCKCHAIN",
        result="REVOKED",
        details='{"reason": "fraud"}',
        user_agent="TestBot/1.0",
    )
    assert log.details == '{"reason": "fraud"}'
    assert log.user_agent == "TestBot/1.0"


@pytest.mark.asyncio
async def test_get_stats(vlog_repo):
    await vlog_repo.create_log(
        diploma_number="S1 1111111", verification_method="DB", result="VALID"
    )
    await vlog_repo.create_log(
        diploma_number="S2 2222222", verification_method="DB", result="VALID"
    )
    await vlog_repo.create_log(
        diploma_number="S3 3333333", verification_method="DB", result="NOT_FOUND"
    )
    await vlog_repo.create_log(
        diploma_number="S4 4444444", verification_method="DB", result="REVOKED"
    )
    stats = await vlog_repo.get_stats(days=30)
    assert stats["total_checks"] == 4
    assert stats["found_count"] == 2
    assert stats["not_found_count"] == 1
    assert stats["revoked_count"] == 1


@pytest.mark.asyncio
async def test_get_stats_empty(vlog_repo):
    stats = await vlog_repo.get_stats()
    assert stats["total_checks"] == 0
    assert stats["found_count"] == 0


@pytest.mark.asyncio
async def test_count_today(vlog_repo):
    await vlog_repo.create_log(
        diploma_number="T1 1111111", verification_method="DB", result="VALID"
    )
    await vlog_repo.create_log(
        diploma_number="T2 2222222", verification_method="DB", result="VALID"
    )
    count = await vlog_repo.count_today()
    assert count == 2


@pytest.mark.asyncio
async def test_count_today_empty(vlog_repo):
    count = await vlog_repo.count_today()
    assert count == 0
