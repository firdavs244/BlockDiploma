"""Integration tests for diploma endpoints."""

import uuid

import pytest
from httpx import AsyncClient

from tests.conftest import make_auth_headers

SAMPLE_DIPLOMA = {
    "diploma_number": "AA 0012345",
    "diploma_serial": "A001",
    "student_full_name": "Alisher Navoiy",
    "student_pin": "12345678901234",
    "degree": "BACHELOR",
    "education_form": "KUNDUZGI",
    "speciality": "Kompyuter ilmlari",
    "faculty": "AT fakulteti",
    "graduation_year": 2024,
    "gpa": "4.5",
    # university_id is overridden by the route from user's university
    "university_id": "00000000-0000-0000-0000-000000000000",
}


async def _create_diploma(
    client: AsyncClient, token: str, overrides: dict | None = None
) -> dict:
    """Helper: create a diploma and return the JSON data."""
    body = {**SAMPLE_DIPLOMA, **(overrides or {})}
    resp = await client.post(
        "/api/v1/diplomas",
        headers=make_auth_headers(token),
        json=body,
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["data"]


# ── Create ──────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_create_diploma_operator(client: AsyncClient, seed_users, uni_operator_token):
    """POST /diplomas: operator can create (201)."""
    data = await _create_diploma(client, uni_operator_token)
    assert data["diploma_number"] == "AA 0012345"
    assert data["status"] == "PENDING"
    assert data["university_id"] == str(seed_users["university"].id)


@pytest.mark.asyncio
async def test_create_diploma_admin(client: AsyncClient, seed_users, uni_admin_token):
    """POST /diplomas: uni_admin can create too (201)."""
    data = await _create_diploma(client, uni_admin_token)
    assert data["student_full_name"] == "Alisher Navoiy"


@pytest.mark.asyncio
async def test_create_diploma_ministry_forbidden(
    client: AsyncClient, seed_users, ministry_token
):
    """POST /diplomas: ministry gets 403 (not university role)."""
    resp = await client.post(
        "/api/v1/diplomas",
        headers=make_auth_headers(ministry_token),
        json=SAMPLE_DIPLOMA,
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_create_diploma_no_auth(client: AsyncClient, seed_users):
    """POST /diplomas: no token gets 401."""
    resp = await client.post("/api/v1/diplomas", json=SAMPLE_DIPLOMA)
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_create_diploma_invalid_number_format(
    client: AsyncClient, seed_users, uni_operator_token
):
    """POST /diplomas: invalid diploma_number format gets 422."""
    bad = {**SAMPLE_DIPLOMA, "diploma_number": "bad-number"}
    resp = await client.post(
        "/api/v1/diplomas",
        headers=make_auth_headers(uni_operator_token),
        json=bad,
    )
    assert resp.status_code == 422


# ── List ────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_list_diplomas_empty(client: AsyncClient, seed_users, uni_operator_token):
    """GET /diplomas: empty list returns 200 with no items."""
    resp = await client.get(
        "/api/v1/diplomas", headers=make_auth_headers(uni_operator_token)
    )
    assert resp.status_code == 200
    assert resp.json()["data"] == []


@pytest.mark.asyncio
async def test_list_diplomas_after_create(
    client: AsyncClient, seed_users, uni_operator_token
):
    """GET /diplomas: returns created diploma."""
    await _create_diploma(client, uni_operator_token)
    resp = await client.get(
        "/api/v1/diplomas", headers=make_auth_headers(uni_operator_token)
    )
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


@pytest.mark.asyncio
async def test_list_diplomas_pagination(
    client: AsyncClient, seed_users, uni_operator_token
):
    """GET /diplomas: pagination params work."""
    await _create_diploma(client, uni_operator_token)
    resp = await client.get(
        "/api/v1/diplomas?page=1&size=5",
        headers=make_auth_headers(uni_operator_token),
    )
    assert resp.status_code == 200
    assert "meta" in resp.json()


# ── Get by ID ───────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_diploma_by_id(client: AsyncClient, seed_users, uni_operator_token):
    """GET /diplomas/{id}: returns diploma details."""
    data = await _create_diploma(client, uni_operator_token)
    resp = await client.get(
        f"/api/v1/diplomas/{data['id']}",
        headers=make_auth_headers(uni_operator_token),
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == data["id"]


@pytest.mark.asyncio
async def test_get_diploma_not_found(client: AsyncClient, seed_users, uni_operator_token):
    """GET /diplomas/{id}: 404 for non-existent."""
    fake_id = str(uuid.uuid4())
    resp = await client.get(
        f"/api/v1/diplomas/{fake_id}",
        headers=make_auth_headers(uni_operator_token),
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_get_diploma_admin_sees_all(
    client: AsyncClient, seed_users, uni_operator_token, admin_token
):
    """GET /diplomas/{id}: SUPER_ADMIN can view any diploma."""
    data = await _create_diploma(client, uni_operator_token)
    resp = await client.get(
        f"/api/v1/diplomas/{data['id']}",
        headers=make_auth_headers(admin_token),
    )
    assert resp.status_code == 200


# ── Update ──────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_update_diploma(client: AsyncClient, seed_users, uni_operator_token):
    """PATCH /diplomas/{id}: operator can update own university diploma."""
    data = await _create_diploma(client, uni_operator_token)
    resp = await client.patch(
        f"/api/v1/diplomas/{data['id']}",
        headers=make_auth_headers(uni_operator_token),
        json={"faculty": "Fizika fakulteti"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["faculty"] == "Fizika fakulteti"


@pytest.mark.asyncio
async def test_update_diploma_not_found(
    client: AsyncClient, seed_users, uni_operator_token
):
    """PATCH /diplomas/{id}: 404 for non-existent."""
    fake_id = str(uuid.uuid4())
    resp = await client.patch(
        f"/api/v1/diplomas/{fake_id}",
        headers=make_auth_headers(uni_operator_token),
        json={"faculty": "X"},
    )
    assert resp.status_code == 404


# ── Revoke ──────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_revoke_diploma_uni_admin(
    client: AsyncClient, seed_users, uni_operator_token, uni_admin_token
):
    """POST /diplomas/{id}/revoke: uni_admin can revoke (200)."""
    data = await _create_diploma(client, uni_operator_token)
    resp = await client.post(
        f"/api/v1/diplomas/{data['id']}/revoke",
        headers=make_auth_headers(uni_admin_token),
        json={"reason": "Fraudulent document"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "REVOKED"


@pytest.mark.asyncio
async def test_revoke_diploma_operator_forbidden(
    client: AsyncClient, seed_users, uni_operator_token
):
    """POST /diplomas/{id}/revoke: operator gets 403."""
    data = await _create_diploma(client, uni_operator_token)
    resp = await client.post(
        f"/api/v1/diplomas/{data['id']}/revoke",
        headers=make_auth_headers(uni_operator_token),
        json={"reason": "Test"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_revoke_diploma_admin(
    client: AsyncClient, seed_users, uni_operator_token, admin_token
):
    """POST /diplomas/{id}/revoke: SUPER_ADMIN can revoke any."""
    data = await _create_diploma(client, uni_operator_token)
    resp = await client.post(
        f"/api/v1/diplomas/{data['id']}/revoke",
        headers=make_auth_headers(admin_token),
        json={"reason": "Admin override"},
    )
    assert resp.status_code == 200


# ── History ─────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_diploma_history(client: AsyncClient, seed_users, uni_operator_token):
    """GET /diplomas/{id}/history: returns version history."""
    data = await _create_diploma(client, uni_operator_token)
    resp = await client.get(
        f"/api/v1/diplomas/{data['id']}/history",
        headers=make_auth_headers(uni_operator_token),
    )
    assert resp.status_code == 200


# ── QR ──────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_diploma_qr(client: AsyncClient, seed_users, uni_operator_token):
    """GET /diplomas/{id}/qr: returns QR data."""
    data = await _create_diploma(client, uni_operator_token)
    resp = await client.get(
        f"/api/v1/diplomas/{data['id']}/qr",
        headers=make_auth_headers(uni_operator_token),
    )
    assert resp.status_code == 200
    qr_data = resp.json()["data"]
    assert "verification_url" in qr_data
    assert "diploma_hash" in qr_data


@pytest.mark.asyncio
async def test_diploma_qr_no_auth(client: AsyncClient, seed_users, uni_operator_token):
    """GET /diplomas/{id}/qr: no auth gets 401."""
    data = await _create_diploma(client, uni_operator_token)
    resp = await client.get(f"/api/v1/diplomas/{data['id']}/qr")
    assert resp.status_code == 401
