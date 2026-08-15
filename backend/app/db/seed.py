"""Database seeding for development environment."""

import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.university import University
from app.models.user import User

logger = logging.getLogger(__name__)


async def seed_database(session: AsyncSession) -> None:
    """Create initial records if the database is empty.

    Only runs in ENVIRONMENT=development. Skips if any users exist.

    Seeds:
    1. SUPER_ADMIN user
    2. MINISTRY user
    3. Test university (BuxDU)
    4. UNIVERSITY_ADMIN user
    5. UNIVERSITY_OPERATOR user
    """
    result = await session.execute(select(User).limit(1))
    if result.scalar_one_or_none() is not None:
        logger.info("Database already seeded, skipping.")
        return

    logger.info("Seeding database with initial data...")

    # Create test university
    university = University(
        name="Buxoro Davlat Universiteti",
        code="BUXDU",
        address="Buxoro viloyati, M.Iqbol ko'chasi 11",
        is_active=True,
        wallet_address="0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",
    )
    session.add(university)
    await session.flush()

    # SUPER_ADMIN
    admin = User(
        email="admin@blockdiploma.uz",
        hashed_password=hash_password("Admin123!@#"),
        full_name="System Administrator",
        role="SUPER_ADMIN",
        is_active=True,
    )
    session.add(admin)

    # MINISTRY
    ministry = User(
        email="ministry@blockdiploma.uz",
        hashed_password=hash_password("Ministry123!@#"),
        full_name="Ministry Operator",
        role="MINISTRY",
        is_active=True,
    )
    session.add(ministry)

    # UNIVERSITY_ADMIN
    uni_admin = User(
        email="admin@buxdu.uz",
        hashed_password=hash_password("BuxDU123!@#"),
        full_name="BuxDU Administrator",
        role="UNIVERSITY_ADMIN",
        university_id=university.id,
        is_active=True,
    )
    session.add(uni_admin)

    # UNIVERSITY_OPERATOR
    uni_operator = User(
        email="operator@buxdu.uz",
        hashed_password=hash_password("Operator123!@#"),
        full_name="BuxDU Registrator",
        role="UNIVERSITY_OPERATOR",
        university_id=university.id,
        is_active=True,
    )
    session.add(uni_operator)

    await session.flush()
    logger.info(
        "Seeded: 1 university (%s), 4 users (admin, ministry, uni_admin, uni_operator)",
        university.code,
    )
