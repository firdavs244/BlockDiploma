"""Integration tests for authentication endpoints."""

import pytest
from httpx import AsyncClient

from tests.conftest import make_auth_headers


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, seed_users):
    """POST /auth/login returns 200 with correct credentials."""
    resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@blockdiploma.uz",
        "password": "Admin123!@#",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True


@pytest.mark.asyncio
async def test_login_returns_tokens(client: AsyncClient, seed_users):
    """POST /auth/login returns access and refresh tokens."""
    resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@blockdiploma.uz",
        "password": "Admin123!@#",
    })
    tokens = resp.json()["data"]
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert tokens["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, seed_users):
    """POST /auth/login returns 401 with wrong password."""
    resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@blockdiploma.uz",
        "password": "WrongPassword1!",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_email(client: AsyncClient, seed_users):
    """POST /auth/login returns 401 for non-existent email."""
    resp = await client.post("/api/v1/auth/login", json={
        "email": "nobody@blockdiploma.uz",
        "password": "Whatever123!",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_login_missing_fields(client: AsyncClient, seed_users):
    """POST /auth/login returns 422 with missing fields."""
    resp = await client.post("/api/v1/auth/login", json={"email": "a@b.com"})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_refresh_success(client: AsyncClient, seed_users):
    """POST /auth/refresh returns 200 with valid refresh token."""
    login_resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@blockdiploma.uz",
        "password": "Admin123!@#",
    })
    refresh_token = login_resp.json()["data"]["refresh_token"]

    resp = await client.post("/api/v1/auth/refresh", json={
        "refresh_token": refresh_token,
    })
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "access_token" in data


@pytest.mark.asyncio
async def test_refresh_invalid_token(client: AsyncClient, seed_users):
    """POST /auth/refresh returns 401 with invalid token."""
    resp = await client.post("/api/v1/auth/refresh", json={
        "refresh_token": "invalid.token.here",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_with_access_token(client: AsyncClient, seed_users):
    """POST /auth/refresh returns 401 with access token (wrong type)."""
    login_resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@blockdiploma.uz",
        "password": "Admin123!@#",
    })
    assert login_resp.status_code == 200, login_resp.text
    access_token = login_resp.json()["data"]["access_token"]

    resp = await client.post("/api/v1/auth/refresh", json={
        "refresh_token": access_token,
    })
    # Using an access token as refresh should fail
    assert resp.status_code in (401, 422)


@pytest.mark.asyncio
async def test_me_returns_profile(client: AsyncClient, seed_users, admin_token):
    """GET /auth/me returns 200 with valid token."""
    resp = await client.get(
        "/api/v1/auth/me", headers=make_auth_headers(admin_token)
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["email"] == "admin@blockdiploma.uz"
    assert data["role"] == "SUPER_ADMIN"


@pytest.mark.asyncio
async def test_me_without_token(client: AsyncClient, seed_users):
    """GET /auth/me returns 401 without token."""
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_expired_token(client: AsyncClient, seed_users):
    """GET /auth/me returns 401 with expired token."""
    from datetime import datetime, timedelta, timezone
    from jose import jwt
    from app.config import settings

    expired_payload = {
        "sub": str(seed_users["admin"].id),
        "role": "SUPER_ADMIN",
        "type": "access",
        "exp": datetime.now(timezone.utc) - timedelta(hours=1),
        "iat": datetime.now(timezone.utc) - timedelta(hours=2),
    }
    expired_token = jwt.encode(expired_payload, settings.SECRET_KEY, algorithm="HS256")
    resp = await client.get(
        "/api/v1/auth/me", headers=make_auth_headers(expired_token)
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_create_user_admin_creates_ministry(
    client: AsyncClient, seed_users, admin_token
):
    """POST /auth/users: admin creates ministry user (201)."""
    resp = await client.post(
        "/api/v1/auth/users",
        headers=make_auth_headers(admin_token),
        json={
            "email": "newministry@test.uz",
            "password": "NewPass123!@",
            "full_name": "New Ministry",
            "role": "MINISTRY",
        },
    )
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["email"] == "newministry@test.uz"
    assert data["role"] == "MINISTRY"


@pytest.mark.asyncio
async def test_create_user_ministry_creates_uni_admin(
    client: AsyncClient, seed_users, ministry_token
):
    """POST /auth/users: ministry creates uni_admin (201)."""
    resp = await client.post(
        "/api/v1/auth/users",
        headers=make_auth_headers(ministry_token),
        json={
            "email": "newadmin@buxdu.uz",
            "password": "NewPass123!@",
            "full_name": "New Uni Admin",
            "role": "UNIVERSITY_ADMIN",
            "university_id": str(seed_users["university"].id),
        },
    )
    assert resp.status_code == 201


@pytest.mark.asyncio
async def test_create_user_operator_cannot_create(
    client: AsyncClient, seed_users, uni_operator_token
):
    """POST /auth/users: operator gets 403."""
    resp = await client.post(
        "/api/v1/auth/users",
        headers=make_auth_headers(uni_operator_token),
        json={
            "email": "someone@test.uz",
            "password": "SomePass123!",
            "full_name": "Someone",
            "role": "UNIVERSITY_OPERATOR",
        },
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_create_user_duplicate_email(
    client: AsyncClient, seed_users, admin_token
):
    """POST /auth/users: duplicate email returns 409."""
    resp = await client.post(
        "/api/v1/auth/users",
        headers=make_auth_headers(admin_token),
        json={
            "email": "admin@blockdiploma.uz",
            "password": "SomePass123!",
            "full_name": "Duplicate",
            "role": "MINISTRY",
        },
    )
    assert resp.status_code == 409
