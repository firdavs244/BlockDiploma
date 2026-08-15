"""Integration tests for statistics endpoints."""

import pytest
from httpx import AsyncClient

from tests.conftest import make_auth_headers

SAMPLE_DIPLOMA = {
    "diploma_number": "CC 0099999",
    "diploma_serial": "C009",
    "student_full_name": "Ahmad al-Farg'oniy",
    "student_pin": "11223344556677",
    "degree": "PHD",
    "education_form": "KUNDUZGI",
    "speciality": "Matematika",
    "faculty": "Aniq-fanlar",
    "graduation_year": 2024,
    "gpa": "4.8",
    "university_id": "00000000-0000-0000-0000-000000000000",
}


# ── Public stats ────────────────────────────────────────────


@pytest.mark.asyncio
async def test_public_stats_no_auth(client: AsyncClient, seed_users):
    """GET /stats/public: works without auth."""
    resp = await client.get("/api/v1/stats/public")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "total_diplomas" in data
    assert "total_universities" in data


@pytest.mark.asyncio
async def test_public_stats_after_diploma(
    client: AsyncClient, seed_users, uni_operator_token
):
    """GET /stats/public: counts increase after issuing."""
    # Issue a diploma first
    resp = await client.post(
        "/api/v1/diplomas",
        headers=make_auth_headers(uni_operator_token),
        json=SAMPLE_DIPLOMA,
    )
    assert resp.status_code == 201

    resp = await client.get("/api/v1/stats/public")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total_diplomas"] >= 1


# ── Admin stats ─────────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_stats_super_admin(client: AsyncClient, seed_users, admin_token):
    """GET /stats/admin: super_admin gets 200."""
    resp = await client.get(
        "/api/v1/stats/admin", headers=make_auth_headers(admin_token)
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "total_users" in data


@pytest.mark.asyncio
async def test_admin_stats_ministry(client: AsyncClient, seed_users, ministry_token):
    """GET /stats/admin: ministry gets 200."""
    resp = await client.get(
        "/api/v1/stats/admin", headers=make_auth_headers(ministry_token)
    )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_admin_stats_operator_forbidden(
    client: AsyncClient, seed_users, uni_operator_token
):
    """GET /stats/admin: operator gets 403."""
    resp = await client.get(
        "/api/v1/stats/admin", headers=make_auth_headers(uni_operator_token)
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_admin_stats_no_auth(client: AsyncClient, seed_users):
    """GET /stats/admin: no token gets 401."""
    resp = await client.get("/api/v1/stats/admin")
    assert resp.status_code == 401


# ── University stats ────────────────────────────────────────


@pytest.mark.asyncio
async def test_university_stats_uni_admin(
    client: AsyncClient, seed_users, uni_admin_token
):
    """GET /stats/university/{id}: uni_admin sees own stats."""
    uid = str(seed_users["university"].id)
    resp = await client.get(
        f"/api/v1/stats/university/{uid}",
        headers=make_auth_headers(uni_admin_token),
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "total_diplomas" in data


@pytest.mark.asyncio
async def test_university_stats_super_admin_any(
    client: AsyncClient, seed_users, admin_token
):
    """GET /stats/university/{id}: super_admin can view any."""
    uid = str(seed_users["university"].id)
    resp = await client.get(
        f"/api/v1/stats/university/{uid}",
        headers=make_auth_headers(admin_token),
    )
    assert resp.status_code == 200
