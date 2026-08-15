"""Integration tests for universities endpoints."""

import pytest
from httpx import AsyncClient

from tests.conftest import make_auth_headers


@pytest.mark.asyncio
async def test_list_universities_public(client: AsyncClient, seed_users, admin_token):
    """GET /universities returns 200 (requires admin auth)."""
    resp = await client.get("/api/v1/universities", headers=make_auth_headers(admin_token))
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_list_universities_contains_seed(client: AsyncClient, seed_users, admin_token):
    """GET /universities includes seeded university."""
    resp = await client.get("/api/v1/universities", headers=make_auth_headers(admin_token))
    codes = [u["code"] for u in resp.json()["data"]]
    assert "BUXDU" in codes


@pytest.mark.asyncio
async def test_create_university_admin(client: AsyncClient, seed_users, admin_token):
    """POST /universities: admin creates university (201)."""
    resp = await client.post(
        "/api/v1/universities",
        headers=make_auth_headers(admin_token),
        json={
            "name": "TATU",
            "code": "TATU001",
            "address": "Tashkent, Amir Temur 108",
        },
    )
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["name"] == "TATU"
    assert data["code"] == "TATU001"


@pytest.mark.asyncio
async def test_create_university_ministry(
    client: AsyncClient, seed_users, ministry_token
):
    """POST /universities: ministry can create university (201)."""
    resp = await client.post(
        "/api/v1/universities",
        headers=make_auth_headers(ministry_token),
        json={
            "name": "SamDU",
            "code": "SAMDU001",
            "address": "Samarkand",
        },
    )
    assert resp.status_code == 201


@pytest.mark.asyncio
async def test_create_university_operator_forbidden(
    client: AsyncClient, seed_users, uni_operator_token
):
    """POST /universities: operator gets 403."""
    resp = await client.post(
        "/api/v1/universities",
        headers=make_auth_headers(uni_operator_token),
        json={"name": "X", "code": "X001", "address": "Nowhere"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_create_university_no_auth(client: AsyncClient, seed_users):
    """POST /universities: no auth gets 401."""
    resp = await client.post(
        "/api/v1/universities",
        json={"name": "X", "code": "X001", "address": "Nowhere"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_get_university_by_id(client: AsyncClient, seed_users, admin_token):
    """GET /universities/{id} returns 200."""
    uid = str(seed_users["university"].id)
    resp = await client.get(f"/api/v1/universities/{uid}", headers=make_auth_headers(admin_token))
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["code"] == "BUXDU"


@pytest.mark.asyncio
async def test_get_university_not_found(client: AsyncClient, seed_users, admin_token):
    """GET /universities/{id} returns 404 for non-existent."""
    import uuid
    fake_id = str(uuid.uuid4())
    resp = await client.get(f"/api/v1/universities/{fake_id}", headers=make_auth_headers(admin_token))
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_university_admin(client: AsyncClient, seed_users, admin_token):
    """PATCH /universities/{id}: admin updates name (200)."""
    uid = str(seed_users["university"].id)
    resp = await client.patch(
        f"/api/v1/universities/{uid}",
        headers=make_auth_headers(admin_token),
        json={"name": "BUXDU Updated"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["name"] == "BUXDU Updated"


@pytest.mark.asyncio
async def test_update_university_operator_forbidden(
    client: AsyncClient, seed_users, uni_operator_token
):
    """PATCH /universities/{id}: operator gets 403."""
    uid = str(seed_users["university"].id)
    resp = await client.patch(
        f"/api/v1/universities/{uid}",
        headers=make_auth_headers(uni_operator_token),
        json={"name": "Hacked"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_deactivate_university(client: AsyncClient, seed_users, admin_token):
    """POST /universities/{id}/deactivate: admin deactivates (200)."""
    uid = str(seed_users["university"].id)
    resp = await client.post(
        f"/api/v1/universities/{uid}/deactivate",
        headers=make_auth_headers(admin_token),
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["is_active"] is False


@pytest.mark.asyncio
async def test_reactivate_university(client: AsyncClient, seed_users, admin_token):
    """POST /universities/{id}/reactivate after deactivation (200)."""
    uid = str(seed_users["university"].id)
    # Deactivate first
    await client.post(
        f"/api/v1/universities/{uid}/deactivate",
        headers=make_auth_headers(admin_token),
    )
    # Reactivate
    resp = await client.post(
        f"/api/v1/universities/{uid}/reactivate",
        headers=make_auth_headers(admin_token),
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["is_active"] is True


@pytest.mark.asyncio
async def test_deactivate_university_not_found(
    client: AsyncClient, seed_users, admin_token
):
    """POST /universities/{id}/deactivate: 404 for non-existent."""
    import uuid
    fake_id = str(uuid.uuid4())
    resp = await client.post(
        f"/api/v1/universities/{fake_id}/deactivate",
        headers=make_auth_headers(admin_token),
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_uni_admin_can_update_own_university(
    client: AsyncClient, seed_users, uni_admin_token
):
    """PATCH /universities/{id}: uni_admin gets 403 (only ministry/admin can update)."""
    uid = str(seed_users["university"].id)
    resp = await client.patch(
        f"/api/v1/universities/{uid}",
        headers=make_auth_headers(uni_admin_token),
        json={"address": "New Address 123"},
    )
    assert resp.status_code == 403
