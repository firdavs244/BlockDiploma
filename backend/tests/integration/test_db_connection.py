import uuid

import pytest
from sqlalchemy import inspect, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.models.diploma import Diploma
from app.models.university import University
from app.models.user import User


@pytest.mark.asyncio
async def test_database_connection(db_session: AsyncSession) -> None:
    """Test that the database connection works."""
    result = await db_session.execute(text("SELECT 1"))
    assert result.scalar() == 1


@pytest.mark.asyncio
async def test_all_tables_created(test_engine: AsyncEngine) -> None:
    """Test that all expected tables exist in the database."""
    expected_tables = {
        "universities",
        "users",
        "diplomas",
        "diploma_versions",
        "audit_logs",
        "verification_logs",
    }

    def get_tables(connection):  # type: ignore[no-untyped-def]
        inspector = inspect(connection)
        return set(inspector.get_table_names())

    async with test_engine.connect() as conn:
        tables = await conn.run_sync(get_tables)
    for table in expected_tables:
        assert table in tables, f"Table '{table}' not found in database"


@pytest.mark.asyncio
async def test_create_and_read_university(db_session: AsyncSession) -> None:
    """Test creating and reading a University record."""
    university = University(
        name="Toshkent Davlat Texnika Universiteti",
        code="TDTU",
        email="info@tdtu.uz",
    )
    db_session.add(university)
    await db_session.flush()

    result = await db_session.execute(
        select(University).where(University.code == "TDTU")
    )
    fetched = result.scalar_one()
    assert fetched.name == "Toshkent Davlat Texnika Universiteti"
    assert fetched.code == "TDTU"
    assert fetched.is_active is True


@pytest.mark.asyncio
async def test_create_and_read_user(db_session: AsyncSession) -> None:
    """Test creating and reading a User record."""
    university = University(name="Test University", code=f"TEST_{uuid.uuid4().hex[:6].upper()}")
    db_session.add(university)
    await db_session.flush()

    user = User(
        email=f"test_{uuid.uuid4().hex[:8]}@example.com",
        hashed_password="hashed_test_password",
        full_name="Test User",
        role="UNIVERSITY_ADMIN",
        university_id=university.id,
    )
    db_session.add(user)
    await db_session.flush()

    result = await db_session.execute(select(User).where(User.id == user.id))
    fetched = result.scalar_one()
    assert fetched.full_name == "Test User"
    assert fetched.role == "UNIVERSITY_ADMIN"


@pytest.mark.asyncio
async def test_create_and_read_diploma(db_session: AsyncSession) -> None:
    """Test creating and reading a Diploma record."""
    university = University(
        name="Diploma Test University",
        code=f"DTU_{uuid.uuid4().hex[:6].upper()}",
    )
    db_session.add(university)
    await db_session.flush()

    user = User(
        email=f"operator_{uuid.uuid4().hex[:8]}@example.com",
        hashed_password="hashed_password",
        full_name="Operator User",
        role="UNIVERSITY_OPERATOR",
        university_id=university.id,
    )
    db_session.add(user)
    await db_session.flush()

    diploma = Diploma(
        diploma_number="AA 0012345",
        diploma_serial="AA",
        student_full_name="Aliyev Jasur Karimovich",
        student_pin="12345678901234",
        degree="BACHELOR",
        education_form="KUNDUZGI",
        speciality="Computer Science",
        faculty="IT Faculty",
        graduation_year=2025,
        status="ACTIVE",
        university_id=university.id,
        registered_by_id=user.id,
    )
    db_session.add(diploma)
    await db_session.flush()

    result = await db_session.execute(
        select(Diploma).where(Diploma.id == diploma.id)
    )
    fetched = result.scalar_one()
    assert fetched.diploma_number == "AA 0012345"
    assert fetched.student_full_name == "Aliyev Jasur Karimovich"
    assert fetched.status == "ACTIVE"


@pytest.mark.asyncio
async def test_unique_constraint_diploma_number_university(
    db_session: AsyncSession,
) -> None:
    """Test that duplicate diploma_number + university_id should fail."""
    university = University(
        name="Unique Test University",
        code=f"UNQ_{uuid.uuid4().hex[:6].upper()}",
    )
    db_session.add(university)
    await db_session.flush()

    user = User(
        email=f"unq_operator_{uuid.uuid4().hex[:8]}@example.com",
        hashed_password="hashed_password",
        full_name="Unique Test Operator",
        role="UNIVERSITY_OPERATOR",
        university_id=university.id,
    )
    db_session.add(user)
    await db_session.flush()

    diploma1 = Diploma(
        diploma_number="BB 0000001",
        diploma_serial="BB",
        student_full_name="Student One",
        student_pin="11111111111111",
        degree="BACHELOR",
        education_form="KUNDUZGI",
        speciality="Mathematics",
        faculty="Science",
        graduation_year=2025,
        status="ACTIVE",
        university_id=university.id,
        registered_by_id=user.id,
    )
    db_session.add(diploma1)
    await db_session.flush()

    diploma2 = Diploma(
        diploma_number="BB 0000001",
        diploma_serial="BB",
        student_full_name="Student Two",
        student_pin="22222222222222",
        degree="MASTER",
        education_form="SIRTQI",
        speciality="Physics",
        faculty="Science",
        graduation_year=2025,
        status="PENDING",
        university_id=university.id,
        registered_by_id=user.id,
    )
    db_session.add(diploma2)

    with pytest.raises(IntegrityError):
        await db_session.flush()
