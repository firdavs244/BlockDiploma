"""Tests for BaseRepository."""

import uuid

import pytest
import pytest_asyncio
from sqlalchemy import String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin
from app.repositories.base import BaseRepository


class SampleModel(TimestampMixin, Base):
    __tablename__ = "sample_models"
    name: Mapped[str] = mapped_column(String(100), nullable=False)


@pytest_asyncio.fixture
async def sample_repo(db_session: AsyncSession) -> BaseRepository[SampleModel]:
    return BaseRepository(SampleModel, db_session)


@pytest.mark.asyncio
async def test_create(sample_repo: BaseRepository):
    item = await sample_repo.create(name="test")
    assert item.name == "test"
    assert item.id is not None


@pytest.mark.asyncio
async def test_get_by_id(sample_repo: BaseRepository):
    item = await sample_repo.create(name="findme")
    found = await sample_repo.get_by_id(item.id)
    assert found is not None
    assert found.name == "findme"


@pytest.mark.asyncio
async def test_get_by_id_not_found(sample_repo: BaseRepository):
    result = await sample_repo.get_by_id(uuid.uuid4())
    assert result is None


@pytest.mark.asyncio
async def test_get_all(sample_repo: BaseRepository):
    await sample_repo.create(name="a")
    await sample_repo.create(name="b")
    await sample_repo.create(name="c")
    items = await sample_repo.get_all()
    assert len(items) == 3


@pytest.mark.asyncio
async def test_get_all_with_pagination(sample_repo: BaseRepository):
    for i in range(5):
        await sample_repo.create(name=f"item{i}")
    page = await sample_repo.get_all(skip=2, limit=2)
    assert len(page) == 2


@pytest.mark.asyncio
async def test_update(sample_repo: BaseRepository):
    item = await sample_repo.create(name="old")
    updated = await sample_repo.update(item.id, name="new")
    assert updated is not None
    assert updated.name == "new"


@pytest.mark.asyncio
async def test_update_not_found(sample_repo: BaseRepository):
    result = await sample_repo.update(uuid.uuid4(), name="x")
    assert result is None


@pytest.mark.asyncio
async def test_delete(sample_repo: BaseRepository):
    item = await sample_repo.create(name="delete_me")
    assert await sample_repo.delete(item.id) is True
    assert await sample_repo.get_by_id(item.id) is None


@pytest.mark.asyncio
async def test_delete_not_found(sample_repo: BaseRepository):
    assert await sample_repo.delete(uuid.uuid4()) is False


@pytest.mark.asyncio
async def test_count(sample_repo: BaseRepository):
    assert await sample_repo.count() == 0
    await sample_repo.create(name="one")
    await sample_repo.create(name="two")
    assert await sample_repo.count() == 2


@pytest.mark.asyncio
async def test_exists(sample_repo: BaseRepository):
    item = await sample_repo.create(name="exists")
    assert await sample_repo.exists(item.id) is True
    assert await sample_repo.exists(uuid.uuid4()) is False
