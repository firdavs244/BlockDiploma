"""Tests for AuditLogRepository."""

import uuid

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.audit_log_repo import AuditLogRepository


@pytest_asyncio.fixture
async def audit_repo(db_session: AsyncSession) -> AuditLogRepository:
    return AuditLogRepository(db_session)


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    user = User(
        email="audit@test.com",
        hashed_password="hash",
        full_name="Audit User",
        role="SUPER_ADMIN",
    )
    db_session.add(user)
    await db_session.flush()
    return user


@pytest.mark.asyncio
async def test_create_log(audit_repo, test_user):
    log = await audit_repo.create_log(
        user_id=test_user.id,
        action="TEST_ACTION",
        entity_type="test",
        entity_id="123",
        details='{"key": "value"}',
    )
    assert log.id is not None
    assert log.action == "TEST_ACTION"
    assert log.entity_type == "test"


@pytest.mark.asyncio
async def test_create_log_without_user(audit_repo):
    log = await audit_repo.create_log(
        user_id=None,
        action="ANONYMOUS_ACTION",
        entity_type="system",
    )
    assert log.user_id is None


@pytest.mark.asyncio
async def test_get_by_user(audit_repo, test_user):
    await audit_repo.create_log(
        user_id=test_user.id, action="A1", entity_type="t1"
    )
    await audit_repo.create_log(
        user_id=test_user.id, action="A2", entity_type="t2"
    )
    logs = await audit_repo.get_by_user(test_user.id)
    assert len(logs) == 2


@pytest.mark.asyncio
async def test_get_by_entity(audit_repo, test_user):
    await audit_repo.create_log(
        user_id=test_user.id,
        action="CREATE",
        entity_type="diploma",
        entity_id="abc",
    )
    await audit_repo.create_log(
        user_id=test_user.id,
        action="UPDATE",
        entity_type="diploma",
        entity_id="abc",
    )
    logs = await audit_repo.get_by_entity("diploma", "abc")
    assert len(logs) == 2


@pytest.mark.asyncio
async def test_get_by_action(audit_repo, test_user):
    await audit_repo.create_log(
        user_id=test_user.id, action="DELETE", entity_type="x"
    )
    await audit_repo.create_log(
        user_id=test_user.id, action="DELETE", entity_type="y"
    )
    await audit_repo.create_log(
        user_id=test_user.id, action="CREATE", entity_type="z"
    )
    logs = await audit_repo.get_by_action("DELETE")
    assert len(logs) == 2


@pytest.mark.asyncio
async def test_get_recent(audit_repo, test_user):
    for i in range(5):
        await audit_repo.create_log(
            user_id=test_user.id, action=f"A{i}", entity_type="test"
        )
    recent = await audit_repo.get_recent(limit=3)
    assert len(recent) == 3


@pytest.mark.asyncio
async def test_get_recent_default_limit(audit_repo, test_user):
    for i in range(3):
        await audit_repo.create_log(
            user_id=test_user.id, action=f"B{i}", entity_type="test"
        )
    recent = await audit_repo.get_recent()
    assert len(recent) == 3
