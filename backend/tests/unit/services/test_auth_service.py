"""Unit tests for AuthService."""

import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.core.exceptions import AlreadyExistsException, AuthenticationException, AuthorizationException
from app.core.security import create_access_token, create_refresh_token, hash_password
from app.services.auth_service import AuthService


def _make_user(
    user_id=None, email="test@test.com", role="UNIVERSITY_OPERATOR",
    is_active=True, university_id=None, password="TestPass123!",
):
    """Create a mock User object."""
    user = MagicMock()
    user.id = user_id or uuid.uuid4()
    user.email = email
    user.full_name = "Test User"
    user.hashed_password = hash_password(password)
    user.role = role
    user.is_active = is_active
    user.university_id = university_id
    return user


def _make_service(user_repo=None, audit_repo=None):
    """Create AuthService with mock repos."""
    user_repo = user_repo or AsyncMock()
    audit_repo = audit_repo or AsyncMock()
    return AuthService(user_repo=user_repo, audit_repo=audit_repo)


@pytest.mark.asyncio
async def test_login_success():
    """Login returns tokens for valid credentials."""
    user = _make_user(password="ValidPass1!")
    user_repo = AsyncMock()
    user_repo.get_by_email.return_value = user
    audit_repo = AsyncMock()
    service = _make_service(user_repo, audit_repo)

    result = await service.login("test@test.com", "ValidPass1!")
    assert "access_token" in result
    assert "refresh_token" in result
    assert result["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_nonexistent_email():
    """Login raises for non-existent email."""
    user_repo = AsyncMock()
    user_repo.get_by_email.return_value = None
    service = _make_service(user_repo)

    with pytest.raises(AuthenticationException) as exc_info:
        await service.login("no@email.com", "password123")
    assert exc_info.value.code == "INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_login_wrong_password():
    """Login raises for wrong password."""
    user = _make_user(password="CorrectPass1!")
    user_repo = AsyncMock()
    user_repo.get_by_email.return_value = user
    service = _make_service(user_repo)

    with pytest.raises(AuthenticationException) as exc_info:
        await service.login("test@test.com", "WrongPass99!")
    assert exc_info.value.code == "INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_login_inactive_user():
    """Login raises for inactive user."""
    user = _make_user(is_active=False)
    user_repo = AsyncMock()
    user_repo.get_by_email.return_value = user
    service = _make_service(user_repo)

    with pytest.raises(AuthenticationException) as exc_info:
        await service.login("test@test.com", "TestPass123!")
    assert exc_info.value.code == "INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_login_creates_audit_log():
    """Login creates an audit log entry on success."""
    user = _make_user(password="ValidPass1!")
    user_repo = AsyncMock()
    user_repo.get_by_email.return_value = user
    audit_repo = AsyncMock()
    service = _make_service(user_repo, audit_repo)

    await service.login("test@test.com", "ValidPass1!", ip_address="1.2.3.4")
    audit_repo.create_log.assert_called_once()
    call_kwargs = audit_repo.create_log.call_args.kwargs
    assert call_kwargs["action"] == "USER_LOGIN"
    assert call_kwargs["ip_address"] == "1.2.3.4"


@pytest.mark.asyncio
async def test_refresh_token_success():
    """Refresh succeeds with valid refresh token."""
    user = _make_user()
    refresh = create_refresh_token(str(user.id))
    user_repo = AsyncMock()
    user_repo.get_by_id.return_value = user
    audit_repo = AsyncMock()
    service = _make_service(user_repo, audit_repo)

    result = await service.refresh_token(refresh)
    assert "access_token" in result
    assert "refresh_token" in result


@pytest.mark.asyncio
async def test_refresh_token_invalid():
    """Refresh raises for invalid token string."""
    service = _make_service()
    with pytest.raises(AuthenticationException):
        await service.refresh_token("not.a.valid.token")


@pytest.mark.asyncio
async def test_refresh_token_wrong_type():
    """Refresh raises when given an access token."""
    user = _make_user()
    access = create_access_token(str(user.id), user.role)
    service = _make_service()

    with pytest.raises(AuthenticationException) as exc_info:
        await service.refresh_token(access)
    assert exc_info.value.code == "INVALID_TOKEN_TYPE"


@pytest.mark.asyncio
async def test_refresh_token_nonexistent_user():
    """Refresh raises when token's user ID doesn't exist."""
    fake_id = str(uuid.uuid4())
    refresh = create_refresh_token(fake_id)
    user_repo = AsyncMock()
    user_repo.get_by_id.return_value = None
    service = _make_service(user_repo)

    with pytest.raises(AuthenticationException) as exc_info:
        await service.refresh_token(refresh)
    assert exc_info.value.code == "USER_NOT_FOUND"


@pytest.mark.asyncio
async def test_create_user_success():
    """Creating a user succeeds with proper permissions."""
    admin = _make_user(role="SUPER_ADMIN")
    user_repo = AsyncMock()
    user_repo.get_by_email.return_value = None
    new_user = _make_user(email="new@test.com", role="MINISTRY")
    user_repo.create.return_value = new_user
    audit_repo = AsyncMock()
    service = _make_service(user_repo, audit_repo)

    result = await service.create_user(
        email="new@test.com", password="NewPass123!",
        full_name="New User", role="MINISTRY",
        university_id=None, created_by=admin,
    )
    assert result.email == "new@test.com"
    user_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_create_user_duplicate_email():
    """Creating a user with existing email raises."""
    admin = _make_user(role="SUPER_ADMIN")
    existing = _make_user(email="dup@test.com")
    user_repo = AsyncMock()
    user_repo.get_by_email.return_value = existing
    service = _make_service(user_repo)

    with pytest.raises(AlreadyExistsException) as exc_info:
        await service.create_user(
            email="dup@test.com", password="SomePass123!",
            full_name="Dup User", role="MINISTRY",
            university_id=None, created_by=admin,
        )
    assert exc_info.value.code == "EMAIL_EXISTS"
