import os
import time
from collections.abc import AsyncGenerator

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.api.v1.dependencies import (
    get_db,
    get_diploma_blockchain_ops,
    get_ipfs_client,
    get_university_blockchain_ops,
)
from app.core.exceptions import AlreadyExistsException, NotFoundException
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.base import Base
from app.models.diploma import Diploma  # noqa: F401
from app.models.diploma_version import DiplomaVersion  # noqa: F401
from app.models.audit_log import AuditLog  # noqa: F401
from app.models.university import University
from app.models.user import User
from app.models.verification_log import VerificationLog  # noqa: F401
from app.services.ipfs.base import BaseIPFSClient, IPFSResult

# Import test-only models so Base.metadata.create_all picks them up
try:
    from tests.unit.repositories.test_base_repository import SampleModel  # noqa: F401
except ImportError:
    pass

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://blockdiploma:blockdiploma_secret_2025@postgres:5432/blockdiploma_test",
)


# ─── Fake blockchain / IPFS implementations ─────────────────


class FakeBlockchainDiplomaOps:
    """Fake blockchain ops that stores data in memory."""

    def __init__(self) -> None:
        """Initialize with empty diploma store."""
        self._diplomas: dict = {}

    def issue(self, diploma_hash, ipfs_hash, address, key):
        """Issue a diploma on the fake blockchain."""
        hash_key = diploma_hash.hex() if isinstance(diploma_hash, bytes) else diploma_hash
        if hash_key in self._diplomas:
            raise AlreadyExistsException(
                code="DIPLOMA_EXISTS", message="Diploma already exists"
            )
        self._diplomas[hash_key] = {
            "exists": True, "is_revoked": False, "version": 1,
            "ipfs_hash": ipfs_hash, "issued_by": address,
            "issued_at": int(time.time()), "updated_at": int(time.time()),
        }
        return {
            "tx_hash": "0x" + "a" * 64,
            "block_number": 1, "gas_used": 100000, "status": 1,
        }

    def verify(self, diploma_hash):
        """Verify a diploma on the fake blockchain."""
        hash_key = diploma_hash.hex() if isinstance(diploma_hash, bytes) else diploma_hash
        return self._diplomas.get(hash_key, {
            "exists": False, "is_revoked": False, "version": 0,
            "ipfs_hash": "", "issued_by": "", "issued_at": 0, "updated_at": 0,
        })

    def revoke(self, diploma_hash, reason, address, key):
        """Revoke a diploma on the fake blockchain."""
        hash_key = diploma_hash.hex() if isinstance(diploma_hash, bytes) else diploma_hash
        if hash_key not in self._diplomas:
            raise NotFoundException(code="DIPLOMA_NOT_FOUND", message="Not found")
        self._diplomas[hash_key]["is_revoked"] = True
        return {
            "tx_hash": "0x" + "b" * 64,
            "block_number": 2, "gas_used": 50000, "status": 1,
        }

    def update(self, diploma_hash, new_ipfs_hash, address, key):
        """Update a diploma on the fake blockchain."""
        hash_key = diploma_hash.hex() if isinstance(diploma_hash, bytes) else diploma_hash
        if hash_key not in self._diplomas:
            raise NotFoundException(code="DIPLOMA_NOT_FOUND", message="Not found")
        d = self._diplomas[hash_key]
        d["ipfs_hash"] = new_ipfs_hash
        d["version"] += 1
        return {
            "tx_hash": "0x" + "c" * 64,
            "block_number": 3, "gas_used": 40000, "status": 1,
        }

    def exists(self, diploma_hash):
        """Check if a diploma exists on the fake blockchain."""
        hash_key = diploma_hash.hex() if isinstance(diploma_hash, bytes) else diploma_hash
        return hash_key in self._diplomas

    def get_total_diplomas(self):
        """Return total diplomas on fake blockchain."""
        return len(self._diplomas)

    def get_total_revoked(self):
        """Return total revoked diplomas on fake blockchain."""
        return sum(1 for d in self._diplomas.values() if d["is_revoked"])


class FakeBlockchainUniversityOps:
    """Fake university blockchain ops."""

    def __init__(self) -> None:
        """Initialize with empty university store."""
        self._universities: dict = {}

    def register(self, wallet_address, name, ministry_addr, ministry_key):
        """Register a university on the fake blockchain."""
        self._universities[wallet_address] = {
            "is_registered": True, "is_active": True, "name": name,
        }
        return {"tx_hash": "0x" + "d" * 64, "block_number": 1, "gas_used": 150000, "status": 1}

    def deactivate(self, wallet_address, ministry_addr, ministry_key):
        """Deactivate university on fake blockchain."""
        if wallet_address in self._universities:
            self._universities[wallet_address]["is_active"] = False
        return {"tx_hash": "0x" + "e" * 64, "block_number": 2, "gas_used": 30000, "status": 1}

    def reactivate(self, wallet_address, ministry_addr, ministry_key):
        """Reactivate university on fake blockchain."""
        if wallet_address in self._universities:
            self._universities[wallet_address]["is_active"] = True
        return {"tx_hash": "0x" + "f" * 64, "block_number": 3, "gas_used": 30000, "status": 1}

    def get_info(self, wallet_address):
        """Get university info from fake blockchain."""
        return self._universities.get(wallet_address, {
            "is_registered": False, "is_active": False, "name": "",
            "registered_at": 0, "diploma_count": 0,
        })

    def is_active(self, wallet_address):
        """Check if university is active on fake blockchain."""
        uni = self._universities.get(wallet_address, {})
        return uni.get("is_active", False)

    def get_total(self):
        """Return total universities on fake blockchain."""
        return len(self._universities)

    def get_diploma_count(self, wallet_address):
        """Return diploma count for university on fake blockchain."""
        return 0


class FakeIPFSClient(BaseIPFSClient):
    """Fake IPFS client for tests."""

    def __init__(self) -> None:
        """Initialize with counter for CID generation."""
        self._counter = 0
        self._data: dict = {}

    async def upload_json(self, data: dict, name: str = "") -> IPFSResult:
        """Upload JSON to fake IPFS."""
        self._counter += 1
        cid = f"QmFake{self._counter:040d}"
        self._data[cid] = data
        return IPFSResult(cid=cid, size=100, name=name)

    async def get_json(self, cid: str) -> dict:
        """Get JSON from fake IPFS."""
        return self._data.get(cid, {})

    async def pin_exists(self, cid: str) -> bool:
        """Check if CID is pinned in fake IPFS."""
        return cid in self._data


# ─── Shared fakes ────────────────────────────────────────────

_fake_diploma_ops = FakeBlockchainDiplomaOps()
_fake_university_ops = FakeBlockchainUniversityOps()
_fake_ipfs = FakeIPFSClient()


# ─── Fixtures ────────────────────────────────────────────────


@pytest_asyncio.fixture
async def test_engine():
    """Create the async engine for a test, create tables, then drop them after."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False, pool_pre_ping=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Provide a transactional database session that rolls back after each test."""
    session_factory = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    async with session_factory() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Provide an async HTTP test client with fake blockchain/IPFS."""

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    # Reset fakes for each test
    _fake_diploma_ops._diplomas.clear()
    _fake_university_ops._universities.clear()
    _fake_ipfs._data.clear()
    _fake_ipfs._counter = 0

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_diploma_blockchain_ops] = lambda: _fake_diploma_ops
    app.dependency_overrides[get_university_blockchain_ops] = lambda: _fake_university_ops
    app.dependency_overrides[get_ipfs_client] = lambda: _fake_ipfs

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def seed_users(db_session: AsyncSession) -> dict:
    """Create all seed users and test university in the test DB."""
    university = University(
        name="Buxoro Davlat Universiteti",
        code="BUXDU",
        address="Buxoro viloyati",
        is_active=True,
        wallet_address="0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",
    )
    db_session.add(university)
    await db_session.flush()

    admin = User(
        email="admin@blockdiploma.uz",
        hashed_password=hash_password("Admin123!@#"),
        full_name="System Administrator",
        role="SUPER_ADMIN",
        is_active=True,
    )
    ministry = User(
        email="ministry@blockdiploma.uz",
        hashed_password=hash_password("Ministry123!@#"),
        full_name="Ministry Operator",
        role="MINISTRY",
        is_active=True,
    )
    uni_admin = User(
        email="admin@buxdu.uz",
        hashed_password=hash_password("BuxDU123!@#"),
        full_name="BuxDU Administrator",
        role="UNIVERSITY_ADMIN",
        university_id=university.id,
        is_active=True,
    )
    uni_operator = User(
        email="operator@buxdu.uz",
        hashed_password=hash_password("Operator123!@#"),
        full_name="BuxDU Registrator",
        role="UNIVERSITY_OPERATOR",
        university_id=university.id,
        is_active=True,
    )
    db_session.add_all([admin, ministry, uni_admin, uni_operator])
    await db_session.flush()

    return {
        "admin": admin,
        "ministry": ministry,
        "university": university,
        "uni_admin": uni_admin,
        "uni_operator": uni_operator,
    }


@pytest_asyncio.fixture
def admin_token(seed_users) -> str:
    """JWT access token for SUPER_ADMIN."""
    return create_access_token(
        user_id=str(seed_users["admin"].id),
        role="SUPER_ADMIN",
    )


@pytest_asyncio.fixture
def ministry_token(seed_users) -> str:
    """JWT access token for MINISTRY user."""
    return create_access_token(
        user_id=str(seed_users["ministry"].id),
        role="MINISTRY",
    )


@pytest_asyncio.fixture
def uni_admin_token(seed_users) -> str:
    """JWT access token for UNIVERSITY_ADMIN."""
    return create_access_token(
        user_id=str(seed_users["uni_admin"].id),
        role="UNIVERSITY_ADMIN",
        university_id=str(seed_users["university"].id),
    )


@pytest_asyncio.fixture
def uni_operator_token(seed_users) -> str:
    """JWT access token for UNIVERSITY_OPERATOR."""
    return create_access_token(
        user_id=str(seed_users["uni_operator"].id),
        role="UNIVERSITY_OPERATOR",
        university_id=str(seed_users["university"].id),
    )


@pytest_asyncio.fixture
def auth_headers(admin_token) -> dict:
    """Authorization headers for admin."""
    return {"Authorization": f"Bearer {admin_token}"}


def make_auth_headers(token: str) -> dict:
    """Create Authorization header dict from a token string."""
    return {"Authorization": f"Bearer {token}"}
