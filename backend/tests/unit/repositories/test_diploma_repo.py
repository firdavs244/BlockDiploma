"""Tests for DiplomaRepository."""

import uuid

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.diploma import DiplomaStatus
from app.models.university import University
from app.models.user import User
from app.repositories.diploma_repo import DiplomaRepository


@pytest_asyncio.fixture
async def setup_data(db_session: AsyncSession):
    """Create a university and user needed for diplomas."""
    uni = University(name="Test Uni", code="TESTREPO")
    db_session.add(uni)
    await db_session.flush()
    user = User(
        email="repo@test.com",
        hashed_password="hash",
        full_name="Repo User",
        role="UNIVERSITY_ADMIN",
        university_id=uni.id,
    )
    db_session.add(user)
    await db_session.flush()
    return uni, user


@pytest_asyncio.fixture
async def diploma_repo(db_session: AsyncSession) -> DiplomaRepository:
    return DiplomaRepository(db_session)


async def _create_diploma(repo, uni_id, user_id, **kwargs):
    defaults = {
        "diploma_number": f"AA {uuid.uuid4().hex[:7].upper()[:7]}",
        "diploma_serial": "AB",
        "student_full_name": "Test Student",
        "student_pin": "12345678901234",
        "degree": "BACHELOR",
        "education_form": "KUNDUZGI",
        "speciality": "Computer Science",
        "faculty": "IT",
        "graduation_year": 2024,
        "university_id": uni_id,
        "registered_by_id": user_id,
        "status": DiplomaStatus.ACTIVE,
    }
    defaults.update(kwargs)
    return await repo.create(**defaults)


@pytest.mark.asyncio
async def test_create_diploma(diploma_repo, setup_data):
    uni, user = setup_data
    diploma = await _create_diploma(diploma_repo, uni.id, user.id)
    assert diploma.id is not None
    assert diploma.status == DiplomaStatus.ACTIVE


@pytest.mark.asyncio
async def test_get_by_number_and_university(diploma_repo, setup_data):
    uni, user = setup_data
    await _create_diploma(
        diploma_repo, uni.id, user.id, diploma_number="AA 1234567"
    )
    found = await diploma_repo.get_by_number_and_university("AA 1234567", uni.id)
    assert found is not None
    assert found.diploma_number == "AA 1234567"


@pytest.mark.asyncio
async def test_get_by_number_and_university_not_found(diploma_repo, setup_data):
    uni, _ = setup_data
    result = await diploma_repo.get_by_number_and_university("ZZ 0000000", uni.id)
    assert result is None


@pytest.mark.asyncio
async def test_get_by_diploma_number_alias(diploma_repo, setup_data):
    uni, user = setup_data
    await _create_diploma(
        diploma_repo, uni.id, user.id, diploma_number="CC 9999999"
    )
    found = await diploma_repo.get_by_diploma_number("CC 9999999", uni.id)
    assert found is not None
    assert found.diploma_number == "CC 9999999"


@pytest.mark.asyncio
async def test_get_by_student_pin(diploma_repo, setup_data):
    uni, user = setup_data
    await _create_diploma(
        diploma_repo, uni.id, user.id, student_pin="99999999999999"
    )
    results = await diploma_repo.get_by_student_pin("99999999999999")
    assert len(results) == 1


@pytest.mark.asyncio
async def test_get_by_university(diploma_repo, setup_data):
    uni, user = setup_data
    await _create_diploma(diploma_repo, uni.id, user.id)
    await _create_diploma(diploma_repo, uni.id, user.id)
    results = await diploma_repo.get_by_university(uni.id)
    assert len(results) == 2


@pytest.mark.asyncio
async def test_get_by_status(diploma_repo, setup_data):
    uni, user = setup_data
    await _create_diploma(
        diploma_repo, uni.id, user.id, status=DiplomaStatus.PENDING
    )
    await _create_diploma(
        diploma_repo, uni.id, user.id, status=DiplomaStatus.ACTIVE
    )
    pending = await diploma_repo.get_by_status(DiplomaStatus.PENDING)
    assert len(pending) == 1


@pytest.mark.asyncio
async def test_get_by_blockchain_hash(diploma_repo, setup_data):
    uni, user = setup_data
    d = await _create_diploma(diploma_repo, uni.id, user.id)
    await diploma_repo.update(d.id, blockchain_diploma_hash="0xabc123")
    found = await diploma_repo.get_by_blockchain_hash("0xabc123")
    assert found is not None


@pytest.mark.asyncio
async def test_count_by_university(diploma_repo, setup_data):
    uni, user = setup_data
    await _create_diploma(diploma_repo, uni.id, user.id)
    await _create_diploma(diploma_repo, uni.id, user.id)
    count = await diploma_repo.count_by_university(uni.id)
    assert count == 2


@pytest.mark.asyncio
async def test_count_by_status(diploma_repo, setup_data):
    uni, user = setup_data
    await _create_diploma(
        diploma_repo, uni.id, user.id, status=DiplomaStatus.REVOKED
    )
    count = await diploma_repo.count_by_status(DiplomaStatus.REVOKED)
    assert count == 1


@pytest.mark.asyncio
async def test_search_by_student_name(diploma_repo, setup_data):
    uni, user = setup_data
    await _create_diploma(
        diploma_repo, uni.id, user.id, student_full_name="Alisher Navoi"
    )
    await _create_diploma(
        diploma_repo, uni.id, user.id, student_full_name="Ahmad Donish"
    )
    results = await diploma_repo.search_by_student_name("alisher")
    assert len(results) == 1
    assert results[0].student_full_name == "Alisher Navoi"


@pytest.mark.asyncio
async def test_search_combined(diploma_repo, setup_data):
    uni, user = setup_data
    await _create_diploma(
        diploma_repo, uni.id, user.id,
        student_full_name="Kamolov Rustam",
        diploma_number="KR 1111111",
    )
    await _create_diploma(
        diploma_repo, uni.id, user.id,
        student_full_name="Ismoilov Sardor",
        diploma_number="IS 2222222",
    )
    # Search by student name
    results = await diploma_repo.search("kamolov")
    assert len(results) == 1
    # Search by diploma number
    results = await diploma_repo.search("IS 222")
    assert len(results) == 1
    # Search with university filter
    results = await diploma_repo.search("kamolov", uni.id)
    assert len(results) == 1


@pytest.mark.asyncio
async def test_search_no_results(diploma_repo, setup_data):
    results = await diploma_repo.search("nonexistent_xyz_123")
    assert len(results) == 0
