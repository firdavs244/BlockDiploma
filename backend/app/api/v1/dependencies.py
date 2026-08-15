"""Shared dependencies for API v1 routes."""

from uuid import UUID

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import UserRole
from app.core.exceptions import AuthenticationException, AuthorizationException
from app.core.security import ACCESS_TOKEN_TYPE, decode_token
from app.db.session import get_db
from app.models.user import User
from app.repositories.audit_log_repo import AuditLogRepository
from app.repositories.diploma_repo import DiplomaRepository
from app.repositories.university_repo import UniversityRepository
from app.repositories.user_repo import UserRepository
from app.repositories.verification_log_repo import VerificationLogRepository
from app.services.auth_service import AuthService
from app.services.blockchain.client import BlockchainClient
from app.services.blockchain.diploma_ops import DiplomaBlockchainOps
from app.services.blockchain.university_ops import UniversityBlockchainOps
from app.services.diploma_service import DiplomaService
from app.services.ipfs import create_ipfs_client
from app.services.ipfs.base import BaseIPFSClient
from app.services.stats_service import StatsService
from app.services.university_service import UniversityService
from app.services.telegram_service import TelegramService

# ─── Singleton instances ─────────────────────────────────

_blockchain_client: BlockchainClient | None = None
_ipfs_client: BaseIPFSClient | None = None
_telegram_service: TelegramService | None = None

security_scheme = HTTPBearer(auto_error=False)


def get_blockchain_client() -> BlockchainClient:
    """Provide a singleton BlockchainClient."""
    global _blockchain_client
    if _blockchain_client is None:
        _blockchain_client = BlockchainClient()
        _blockchain_client.initialize()
    return _blockchain_client


def get_diploma_blockchain_ops() -> DiplomaBlockchainOps:
    """Provide DiplomaBlockchainOps backed by the singleton client."""
    return DiplomaBlockchainOps(get_blockchain_client())


def get_university_blockchain_ops() -> UniversityBlockchainOps:
    """Provide UniversityBlockchainOps backed by the singleton client."""
    return UniversityBlockchainOps(get_blockchain_client())


def get_ipfs_client() -> BaseIPFSClient:
    """Provide a singleton IPFS client."""
    global _ipfs_client
    if _ipfs_client is None:
        _ipfs_client = create_ipfs_client()
    return _ipfs_client


def get_telegram_service() -> TelegramService:
    """Provide a singleton TelegramService."""
    global _telegram_service
    if _telegram_service is None:
        _telegram_service = TelegramService()
    return _telegram_service


# ─── Auth dependencies ───────────────────────────────────────


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Extract and validate JWT from Authorization header.

    Raises:
        AuthenticationException: If token missing, invalid, or user not found.
    """
    if credentials is None:
        raise AuthenticationException(
            code="TOKEN_MISSING", message="Authentication required"
        )

    payload = decode_token(credentials.credentials)

    if payload.get("type") != ACCESS_TOKEN_TYPE:
        raise AuthenticationException(
            code="INVALID_TOKEN_TYPE", message="Access token required"
        )

    user_id = payload.get("sub")
    if not user_id:
        raise AuthenticationException(
            code="INVALID_TOKEN", message="Invalid token payload"
        )

    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(UUID(user_id))

    if user is None:
        raise AuthenticationException(
            code="USER_NOT_FOUND", message="User not found"
        )
    if not user.is_active:
        raise AuthenticationException(
            code="USER_INACTIVE", message="User account is deactivated"
        )

    return user


async def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> User | None:
    """Same as get_current_user but returns None instead of raising."""
    if credentials is None:
        return None
    try:
        return await get_current_user(credentials, db)
    except AuthenticationException:
        return None


def require_role(*allowed_roles: str):
    """Dependency factory that checks if user has one of the allowed roles."""
    async def check_role(user: User = Depends(get_current_user)) -> User:
        """Verify user has one of the allowed roles."""
        if user.role not in allowed_roles:
            raise AuthorizationException(
                code="INSUFFICIENT_ROLE",
                message=(
                    f"Required role: {', '.join(allowed_roles)}. "
                    f"Your role: {user.role}"
                ),
            )
        return user
    return check_role


def require_university_access():
    """Dependency ensuring the user belongs to a university.

    SUPER_ADMIN and MINISTRY can access any university.
    UNIVERSITY_ADMIN/OPERATOR must have university_id set.
    """
    async def check_access(user: User = Depends(get_current_user)) -> User:
        """Verify university association."""
        if user.role in (UserRole.SUPER_ADMIN, UserRole.MINISTRY):
            return user
        if user.university_id is None:
            raise AuthorizationException(
                code="NO_UNIVERSITY",
                message="User is not associated with any university",
            )
        return user
    return check_access


# ─── Service factories ───────────────────────────────────────


async def get_auth_service(
    db: AsyncSession = Depends(get_db),
) -> AuthService:
    """Create per-request auth service."""
    return AuthService(
        user_repo=UserRepository(db),
        audit_repo=AuditLogRepository(db),
    )


async def get_stats_service(
    db: AsyncSession = Depends(get_db),
) -> StatsService:
    """Create per-request stats service."""
    return StatsService(
        diploma_repo=DiplomaRepository(db),
        university_repo=UniversityRepository(db),
        verification_repo=VerificationLogRepository(db),
        user_repo=UserRepository(db),
    )


async def get_diploma_service(
    db: AsyncSession = Depends(get_db),
) -> DiplomaService:
    """Provide a DiplomaService wired with all dependencies."""
    return DiplomaService(
        diploma_repo=DiplomaRepository(db),
        university_repo=UniversityRepository(db),
        audit_repo=AuditLogRepository(db),
        verification_repo=VerificationLogRepository(db),
        blockchain_diploma_ops=get_diploma_blockchain_ops(),
        ipfs_client=get_ipfs_client(),
        telegram_service=get_telegram_service(),
    )


async def get_university_service(
    db: AsyncSession = Depends(get_db),
) -> UniversityService:
    """Provide a UniversityService wired with all dependencies."""
    return UniversityService(
        university_repo=UniversityRepository(db),
        audit_repo=AuditLogRepository(db),
        blockchain_university_ops=get_university_blockchain_ops(),
        telegram_service=get_telegram_service(),
    )
