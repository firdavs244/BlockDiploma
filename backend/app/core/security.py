"""Security utilities — password hashing and JWT token management."""

from datetime import datetime, timedelta, timezone

from jose import ExpiredSignatureError, JWTError, jwt
from passlib.context import CryptContext

from app.config import settings
from app.core.exceptions import AuthenticationException

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

ACCESS_TOKEN_TYPE = "access"
REFRESH_TOKEN_TYPE = "refresh"
JWT_ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a plaintext password against a bcrypt hash."""
    return pwd_context.verify(plain, hashed)


def create_access_token(
    user_id: str,
    role: str,
    university_id: str | None = None,
) -> str:
    """Create a signed JWT access token.

    Args:
        user_id: UUID of the user as a string.
        role: User role string.
        university_id: Optional UUID of associated university.

    Returns:
        Encoded JWT string.
    """
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "role": role,
        "university_id": university_id,
        "type": ACCESS_TOKEN_TYPE,
        "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        "iat": now,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=JWT_ALGORITHM)


def create_refresh_token(user_id: str) -> str:
    """Create a signed JWT refresh token.

    Args:
        user_id: UUID of the user as a string.

    Returns:
        Encoded JWT string.
    """
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "type": REFRESH_TOKEN_TYPE,
        "exp": now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        "iat": now,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    """Decode and verify a JWT token.

    Args:
        token: Encoded JWT string.

    Returns:
        Token payload dictionary.

    Raises:
        AuthenticationException: If the token is expired or invalid.
    """
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[JWT_ALGORITHM])
    except ExpiredSignatureError:
        raise AuthenticationException(
            code="TOKEN_EXPIRED",
            message="Token has expired",
        )
    except JWTError:
        raise AuthenticationException(
            code="INVALID_TOKEN",
            message="Invalid token",
        )


def create_token_pair(
    user_id: str,
    role: str,
    university_id: str | None = None,
) -> dict:
    """Create both access and refresh tokens.

    Args:
        user_id: UUID of the user as a string.
        role: User role string.
        university_id: Optional UUID of associated university.

    Returns:
        Dict with access_token, refresh_token, and token_type.
    """
    return {
        "access_token": create_access_token(user_id, role, university_id),
        "refresh_token": create_refresh_token(user_id),
        "token_type": "bearer",
    }
