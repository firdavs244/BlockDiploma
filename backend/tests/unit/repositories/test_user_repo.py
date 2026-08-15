"""Tests for UserRepository."""

import uuid

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.university import University
from app.models.user import UserRole
from app.repositories.user_repo import UserRepository


@pytest_asyncio.fixture
async def user_repo(db_session: AsyncSession) -> UserRepository:
    return UserRepository(db_session)


@pytest_asyncio.fixture
async def test_university(db_session: AsyncSession) -> University:
    uni = University(name="User Test Uni", code="UTUSERTEST")
    db_session.add(uni)
    await db_session.flush()
    return uni


async def _create_user(repo, **kwargs):
    defaults = {
        "email": f"user{uuid.uuid4().hex[:6]}@test.com",
        "hashed_password": "hashedpw",
        "full_name": "Test User",
        "role": UserRole.UNIVERSITY_OPERATOR,
    }
    defaults.update(kwargs)
    return await repo.create(**defaults)


@pytest.mark.asyncio
async def test_create_user(user_repo):
    user = await _create_user(user_repo, email="new@test.com")
    assert user.email == "new@test.com"
    assert user.id is not None


@pytest.mark.asyncio
async def test_get_by_email(user_repo):
    await _create_user(user_repo, email="find@test.com")
    found = await user_repo.get_by_email("find@test.com")
    assert found is not None
    assert found.email == "find@test.com"


@pytest.mark.asyncio
async def test_get_by_email_not_found(user_repo):
    assert await user_repo.get_by_email("nope@test.com") is None


@pytest.mark.asyncio
async def test_get_by_role(user_repo):
    await _create_user(user_repo, role=UserRole.SUPER_ADMIN)
    await _create_user(user_repo, role=UserRole.MINISTRY)
    await _create_user(user_repo, role=UserRole.SUPER_ADMIN)

    admins = await user_repo.get_by_role(UserRole.SUPER_ADMIN)
    assert len(admins) == 2


@pytest.mark.asyncio
async def test_get_by_role_string(user_repo):
    await _create_user(user_repo, role=UserRole.MINISTRY)
    results = await user_repo.get_by_role("MINISTRY")
    assert len(results) == 1


@pytest.mark.asyncio
async def test_get_active(user_repo):
    u1 = await _create_user(user_repo)
    u2 = await _create_user(user_repo)
    await user_repo.update(u2.id, is_active=False)

    active = await user_repo.get_active()
    assert len(active) == 1
    assert active[0].id == u1.id


@pytest.mark.asyncio
async def test_get_by_university(user_repo, test_university):
    await _create_user(user_repo, university_id=test_university.id)
    await _create_user(user_repo, university_id=test_university.id)
    await _create_user(user_repo)  # no university

    results = await user_repo.get_by_university(test_university.id)
    assert len(results) == 2


@pytest.mark.asyncio
async def test_get_by_university_id_alias(user_repo, test_university):
    await _create_user(user_repo, university_id=test_university.id)
    results = await user_repo.get_by_university_id(test_university.id)
    assert len(results) == 1
