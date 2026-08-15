"""Authentication business logic service."""

import json
import logging
import uuid

from app.core.constants import AuditAction, EntityType, UserRole
from app.core.exceptions import (
    AlreadyExistsException,
    AuthenticationException,
    AuthorizationException,
)
from app.core.security import (
    create_token_pair,
    decode_token,
    hash_password,
    verify_password,
    REFRESH_TOKEN_TYPE,
)
from app.models.user import User
from app.repositories.audit_log_repo import AuditLogRepository
from app.repositories.user_repo import UserRepository

logger = logging.getLogger(__name__)


class AuthService:
    """Service handling authentication, token management, and user creation."""

    def __init__(
        self,
        user_repo: UserRepository,
        audit_repo: AuditLogRepository,
    ) -> None:
        """Initialize with required repositories."""
        self._user_repo = user_repo
        self._audit_repo = audit_repo

    async def login(
        self,
        email: str,
        password: str,
        ip_address: str | None = None,
    ) -> dict:
        """Authenticate user by email and password.

        Args:
            email: User email address.
            password: Plaintext password.
            ip_address: Client IP for audit logging.

        Returns:
            Token pair dict with access_token, refresh_token, token_type.

        Raises:
            AuthenticationException: If credentials are invalid.
        """
        user = await self._user_repo.get_by_email(email)
        if user is None or not user.is_active:
            raise AuthenticationException(
                code="INVALID_CREDENTIALS",
                message="Invalid email or password",
            )

        if not verify_password(password, user.hashed_password):
            raise AuthenticationException(
                code="INVALID_CREDENTIALS",
                message="Invalid email or password",
            )

        university_id = str(user.university_id) if user.university_id else None
        tokens = create_token_pair(str(user.id), user.role, university_id)

        await self._audit_repo.create_log(
            user_id=user.id,
            action=AuditAction.USER_LOGIN,
            entity_type=EntityType.USER,
            entity_id=str(user.id),
            ip_address=ip_address,
        )

        return tokens

    async def refresh_token(
        self,
        refresh_token_str: str,
        ip_address: str | None = None,
    ) -> dict:
        """Issue new token pair using a valid refresh token.

        Args:
            refresh_token_str: The refresh token string.
            ip_address: Client IP for audit logging.

        Returns:
            New token pair dict.

        Raises:
            AuthenticationException: If refresh token is invalid.
        """
        payload = decode_token(refresh_token_str)

        if payload.get("type") != REFRESH_TOKEN_TYPE:
            raise AuthenticationException(
                code="INVALID_TOKEN_TYPE",
                message="Refresh token required",
            )

        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationException(
                code="INVALID_TOKEN",
                message="Invalid token payload",
            )

        user = await self._user_repo.get_by_id(uuid.UUID(user_id))
        if user is None or not user.is_active:
            raise AuthenticationException(
                code="USER_NOT_FOUND",
                message="User not found or inactive",
            )

        university_id = str(user.university_id) if user.university_id else None
        tokens = create_token_pair(str(user.id), user.role, university_id)

        await self._audit_repo.create_log(
            user_id=user.id,
            action=AuditAction.USER_TOKEN_REFRESH,
            entity_type=EntityType.USER,
            entity_id=str(user.id),
            ip_address=ip_address,
        )

        return tokens

    async def get_current_user_profile(self, user: User) -> User:
        """Return the user (already loaded by dependency).

        Args:
            user: The authenticated User model instance.

        Returns:
            The same User instance.
        """
        return user

    async def create_user(
        self,
        email: str,
        password: str,
        full_name: str,
        role: str,
        university_id: uuid.UUID | None,
        created_by: User,
        ip_address: str | None = None,
    ) -> User:
        """Create a new user account with role-based permission checks.

        Args:
            email: New user email.
            password: New user plaintext password.
            full_name: New user full name.
            role: Role to assign.
            university_id: Optional university association.
            created_by: The user performing the creation.
            ip_address: Client IP for audit logging.

        Returns:
            Created User instance.

        Raises:
            AlreadyExistsException: If email is already taken.
            AuthorizationException: If creator lacks permission.
        """
        self._check_create_permission(created_by, role)

        existing = await self._user_repo.get_by_email(email)
        if existing:
            raise AlreadyExistsException(
                code="EMAIL_EXISTS",
                message="A user with this email already exists",
            )

        # For university roles created by uni_admin, force same university
        if (
            created_by.role == UserRole.UNIVERSITY_ADMIN
            and role == UserRole.UNIVERSITY_OPERATOR
        ):
            university_id = created_by.university_id

        hashed = hash_password(password)
        user = await self._user_repo.create(
            email=email,
            hashed_password=hashed,
            full_name=full_name,
            role=role,
            university_id=university_id,
            is_active=True,
        )

        await self._audit_repo.create_log(
            user_id=created_by.id,
            action=AuditAction.USER_CREATED,
            entity_type=EntityType.USER,
            entity_id=str(user.id),
            details=json.dumps({"email": email, "role": role}),
            ip_address=ip_address,
        )

        return user

    @staticmethod
    def _check_create_permission(creator: User, target_role: str) -> None:
        """Verify the creator has permission to create the target role.

        Rules:
        - SUPER_ADMIN can create any role.
        - MINISTRY can create UNIVERSITY_ADMIN.
        - UNIVERSITY_ADMIN can create UNIVERSITY_OPERATOR.

        Raises:
            AuthorizationException: If permission is denied.
        """
        allowed: dict[str, set[str]] = {
            UserRole.SUPER_ADMIN: {
                UserRole.SUPER_ADMIN,
                UserRole.MINISTRY,
                UserRole.UNIVERSITY_ADMIN,
                UserRole.UNIVERSITY_OPERATOR,
            },
            UserRole.MINISTRY: {UserRole.UNIVERSITY_ADMIN},
            UserRole.UNIVERSITY_ADMIN: {UserRole.UNIVERSITY_OPERATOR},
        }
        creator_allowed = allowed.get(creator.role, set())
        if target_role not in creator_allowed:
            raise AuthorizationException(
                code="CANNOT_CREATE_ROLE",
                message=f"Role {creator.role} cannot create users with role {target_role}",
            )

    async def change_password(
        self,
        user: User,
        current_password: str,
        new_password: str,
    ) -> None:
        """Change user password after verifying current password."""
        if not verify_password(current_password, user.hashed_password):
            raise AuthenticationException(
                code="WRONG_PASSWORD",
                message="Joriy parol noto'g'ri",
            )

        new_hashed = hash_password(new_password)
        await self._user_repo.update(user.id, hashed_password=new_hashed)
