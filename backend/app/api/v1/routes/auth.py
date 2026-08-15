"""Authentication endpoints — login, refresh, profile, user creation/listing."""

from fastapi import APIRouter, Depends, Request

from app.api.v1.dependencies import (
    get_auth_service,
    get_current_user,
    require_role,
)
from app.core.constants import UserRole
from app.core.responses import success_response
from app.db.session import get_db
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.auth import (
    CreateUserRequest,
    LoginRequest,
    PasswordChangeRequest,
    RefreshRequest,
    TokenResponse,
    UserProfile,
)
from app.schemas.user import UserRead
from app.services.auth_service import AuthService
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


def _get_client_ip(request: Request) -> str | None:
    """Extract client IP from request."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else None


@router.post(
    "/login",
    summary="Login with email and password",
    description="Authenticate and receive access + refresh tokens.",
)
async def login(
    body: LoginRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    """Authenticate user and return JWT token pair."""
    tokens = await auth_service.login(
        email=body.email,
        password=body.password,
        ip_address=_get_client_ip(request),
    )
    return success_response(
        TokenResponse(**tokens).model_dump()
    )


@router.post(
    "/refresh",
    summary="Refresh access token",
    description="Issue a new token pair using a valid refresh token.",
)
async def refresh(
    body: RefreshRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    """Refresh the JWT token pair."""
    tokens = await auth_service.refresh_token(
        refresh_token_str=body.refresh_token,
        ip_address=_get_client_ip(request),
    )
    return success_response(
        TokenResponse(**tokens).model_dump()
    )


@router.get(
    "/me",
    summary="Get current user profile",
    description="Return the authenticated user's profile.",
)
async def me(
    user: User = Depends(get_current_user),
) -> dict:
    """Return current user profile."""
    university_name = None
    if user.university and user.university_id:
        university_name = user.university.name

    profile = UserProfile(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        university_id=user.university_id,
        university_name=university_name,
        is_active=user.is_active,
    )
    return success_response(profile.model_dump(mode="json"))


@router.post(
    "/users",
    summary="Create a new user",
    description="Create a user with role-based permission checks.",
    status_code=201,
)
async def create_user(
    body: CreateUserRequest,
    request: Request,
    current_user: User = Depends(
        require_role(
            UserRole.SUPER_ADMIN,
            UserRole.MINISTRY,
            UserRole.UNIVERSITY_ADMIN,
        )
    ),
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    """Create a new user account."""
    user = await auth_service.create_user(
        email=body.email,
        password=body.password,
        full_name=body.full_name,
        role=body.role,
        university_id=body.university_id,
        created_by=current_user,
        ip_address=_get_client_ip(request),
    )
    return success_response(
        UserRead.model_validate(user).model_dump(mode="json")
    )


@router.get(
    "/users",
    summary="List users",
    description="List all users. Scoped by role: university admins see only their users.",
)
async def list_users(
    current_user: User = Depends(
        require_role(
            UserRole.SUPER_ADMIN,
            UserRole.MINISTRY,
            UserRole.UNIVERSITY_ADMIN,
        )
    ),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """List users visible to the current user."""
    user_repo = UserRepository(db)

    if current_user.role in (UserRole.SUPER_ADMIN, UserRole.MINISTRY):
        users = await user_repo.get_all(limit=500)
    else:
        users = await user_repo.get_by_university(
            current_user.university_id, limit=500
        )

    data = [
        UserRead.model_validate(u).model_dump(mode="json") for u in users
    ]
    return success_response(data)


@router.post(
    "/change-password",
    summary="Change password",
    description="Change the current user's password.",
)
async def change_password(
    body: PasswordChangeRequest,
    user: User = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    """Change the authenticated user's password."""
    await auth_service.change_password(
        user=user,
        current_password=body.current_password,
        new_password=body.new_password,
    )
    return success_response({"message": "Parol muvaffaqiyatli o'zgartirildi"})
