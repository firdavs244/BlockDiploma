"""Tests for UniversityRepository."""

import uuid

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.models.university import University
from app.repositories.university_repo import UniversityRepository


@pytest_asyncio.fixture
async def uni_repo(db_session: AsyncSession) -> UniversityRepository:
    return UniversityRepository(db_session)


async def _create_university(repo: UniversityRepository, **kwargs) -> University:
    defaults = {
        "name": f"Test University {uuid.uuid4().hex[:6]}",
        "code": f"TU{uuid.uuid4().hex[:6].upper()}",
    }
    defaults.update(kwargs)
    return await repo.create(**defaults)


@pytest.mark.asyncio
async def test_create_university(uni_repo: UniversityRepository):
    uni = await _create_university(uni_repo, name="Tashkent IT", code="TUIT")
    assert uni.name == "Tashkent IT"
    assert uni.code == "TUIT"
    assert uni.is_active is True


@pytest.mark.asyncio
async def test_get_by_code(uni_repo: UniversityRepository):
    await _create_university(uni_repo, code="ABC123")
    found = await uni_repo.get_by_code("ABC123")
    assert found is not None
    assert found.code == "ABC123"


@pytest.mark.asyncio
async def test_get_by_code_not_found(uni_repo: UniversityRepository):
    assert await uni_repo.get_by_code("NONEXISTENT") is None


@pytest.mark.asyncio
async def test_get_by_code_or_raise_found(uni_repo: UniversityRepository):
    await _create_university(uni_repo, code="RAISE1")
    uni = await uni_repo.get_by_code_or_raise("RAISE1")
    assert uni.code == "RAISE1"


@pytest.mark.asyncio
async def test_get_by_code_or_raise_not_found(uni_repo: UniversityRepository):
    with pytest.raises(NotFoundException):
        await uni_repo.get_by_code_or_raise("NOPE")


@pytest.mark.asyncio
async def test_get_by_wallet_address(uni_repo: UniversityRepository):
    await _create_university(
        uni_repo, code="WALLET1", wallet_address="0x1234567890abcdef1234567890abcdef12345678"
    )
    found = await uni_repo.get_by_wallet_address("0x1234567890abcdef1234567890abcdef12345678")
    assert found is not None


@pytest.mark.asyncio
async def test_get_by_wallet_address_not_found(uni_repo: UniversityRepository):
    assert await uni_repo.get_by_wallet_address("0xdeadbeef") is None


@pytest.mark.asyncio
async def test_get_active(uni_repo: UniversityRepository):
    await _create_university(uni_repo, code="ACTIVE1")
    u2 = await _create_university(uni_repo, code="INACTIVE1")
    await uni_repo.update(u2.id, is_active=False)

    active = await uni_repo.get_active()
    assert len(active) == 1
    assert active[0].code == "ACTIVE1"


@pytest.mark.asyncio
async def test_search(uni_repo: UniversityRepository):
    await _create_university(uni_repo, name="Buxoro Davlat Universiteti", code="BDU")
    await _create_university(uni_repo, name="Samarqand Davlat", code="SDU")
    await _create_university(uni_repo, name="Tashkent Medical", code="TMI")

    results = await uni_repo.search("davlat")
    assert len(results) == 2


@pytest.mark.asyncio
async def test_search_no_results(uni_repo: UniversityRepository):
    results = await uni_repo.search("nonexistent_xyz")
    assert len(results) == 0


@pytest.mark.asyncio
async def test_search_by_name_alias(uni_repo: UniversityRepository):
    await _create_university(uni_repo, name="Alias Test Uni", code="ATU")
    results = await uni_repo.search_by_name("alias")
    assert len(results) == 1


@pytest.mark.asyncio
async def test_deactivate(uni_repo: UniversityRepository):
    uni = await _create_university(uni_repo, code="DEACT")
    assert uni.is_active is True
    result = await uni_repo.deactivate(uni.id)
    assert result is not None
    assert result.is_active is False


@pytest.mark.asyncio
async def test_count(uni_repo: UniversityRepository):
    assert await uni_repo.count() == 0
    await _create_university(uni_repo, code="C1")
    await _create_university(uni_repo, code="C2")
    assert await uni_repo.count() == 2


@pytest.mark.asyncio
async def test_get_all_pagination(uni_repo: UniversityRepository):
    for i in range(5):
        await _create_university(uni_repo, code=f"PAG{i}")
    page = await uni_repo.get_all(skip=2, limit=2)
    assert len(page) == 2
