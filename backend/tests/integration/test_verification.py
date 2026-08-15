"""Integration tests for public verification endpoints."""

import pytest
from httpx import AsyncClient

from tests.conftest import make_auth_headers

SAMPLE_DIPLOMA = {
    "diploma_number": "BB 0054321",
    "diploma_serial": "B005",
    "student_full_name": "Mirzo Ulug'bek",
    "student_pin": "98765432101234",
    "degree": "MASTER",
    "education_form": "KUNDUZGI",
    "speciality": "Astronomiya",
    "faculty": "Fizika-matematika",
    "graduation_year": 2023,
    "gpa": "5.0",
    "university_id": "00000000-0000-0000-0000-000000000000",
}


async def _issue_diploma(client: AsyncClient, token: str) -> dict:
    """Issue a diploma and return its data."""
    resp = await client.post(
        "/api/v1/diplomas",
        headers=make_auth_headers(token),
        json=SAMPLE_DIPLOMA,
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["data"]


# ── Verify by number ────────────────────────────────────────


@pytest.mark.asyncio
async def test_verify_by_number_found(
    client: AsyncClient, seed_users, uni_operator_token
):
    """POST /verify/by-number: finds an issued diploma."""
    await _issue_diploma(client, uni_operator_token)
    resp = await client.post(
        "/api/v1/verify/by-number",
        json={
            "diploma_number": "BB 0054321",
            "university_code": "BUXDU",
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["found"] is True
    assert data["is_revoked"] is False


@pytest.mark.asyncio
async def test_verify_by_number_not_found(client: AsyncClient, seed_users):
    """POST /verify/by-number: returns found=false for unknown."""
    resp = await client.post(
        "/api/v1/verify/by-number",
        json={
            "diploma_number": "ZZ 9999999",
            "university_code": "UNKNOWN",
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["found"] is False


@pytest.mark.asyncio
async def test_verify_by_number_invalid_format(client: AsyncClient, seed_users):
    """POST /verify/by-number: 422 for invalid diploma_number format."""
    resp = await client.post(
        "/api/v1/verify/by-number",
        json={
            "diploma_number": "bad",
            "university_code": "BUXDU",
        },
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_verify_by_number_no_auth_required(client: AsyncClient, seed_users):
    """POST /verify/by-number: works without auth token."""
    resp = await client.post(
        "/api/v1/verify/by-number",
        json={
            "diploma_number": "ZZ 0000001",
            "university_code": "BUXDU",
        },
    )
    # Should be 200 even without token (public endpoint)
    assert resp.status_code == 200


# ── Verify by hash ──────────────────────────────────────────


@pytest.mark.asyncio
async def test_verify_by_hash_found(
    client: AsyncClient, seed_users, uni_operator_token
):
    """POST /verify/by-hash: finds diploma by its blockchain hash."""
    data = await _issue_diploma(client, uni_operator_token)
    diploma_hash = data.get("blockchain_diploma_hash")
    if not diploma_hash:
        pytest.skip("No blockchain hash set on issued diploma")

    resp = await client.post(
        "/api/v1/verify/by-hash",
        json={"diploma_hash": diploma_hash},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["found"] is True


@pytest.mark.asyncio
async def test_verify_by_hash_not_found(client: AsyncClient, seed_users):
    """POST /verify/by-hash: returns found=false for unknown hash."""
    resp = await client.post(
        "/api/v1/verify/by-hash",
        json={"diploma_hash": "0x" + "a" * 64},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["found"] is False


# ── Verify by hash URL (QR) ────────────────────────────────


@pytest.mark.asyncio
async def test_verify_by_hash_url(
    client: AsyncClient, seed_users, uni_operator_token
):
    """GET /verify/{hash}: QR code URL verification."""
    data = await _issue_diploma(client, uni_operator_token)
    diploma_hash = data.get("blockchain_diploma_hash")
    if not diploma_hash:
        pytest.skip("No blockchain hash set on issued diploma")

    resp = await client.get(f"/api/v1/verify/{diploma_hash}")
    assert resp.status_code == 200
    assert resp.json()["data"]["found"] is True


@pytest.mark.asyncio
async def test_verify_by_hash_url_not_found(client: AsyncClient, seed_users):
    """GET /verify/{hash}: unknown hash returns found=false."""
    resp = await client.get("/api/v1/verify/" + "b" * 64)
    assert resp.status_code == 200
    assert resp.json()["data"]["found"] is False


@pytest.mark.asyncio
async def test_verify_revoked_diploma(
    client: AsyncClient, seed_users, uni_operator_token, uni_admin_token
):
    """Verify a revoked diploma shows is_revoked=true."""
    data = await _issue_diploma(client, uni_operator_token)
    # Revoke it
    await client.post(
        f"/api/v1/diplomas/{data['id']}/revoke",
        headers=make_auth_headers(uni_admin_token),
        json={"reason": "Test revocation"},
    )
    # Verify by number
    resp = await client.post(
        "/api/v1/verify/by-number",
        json={
            "diploma_number": "BB 0054321",
            "university_code": "BUXDU",
        },
    )
    assert resp.status_code == 200
    vdata = resp.json()["data"]
    assert vdata["found"] is True
    assert vdata["is_revoked"] is True
