"""Full journey integration test — simulates a complete user workflow."""

import pytest
from httpx import AsyncClient

from tests.conftest import make_auth_headers


DIPLOMA_BASE = {
    "diploma_number": "JJ 0000001",
    "student_full_name": "Journey Test Talaba",
    "student_pin": "12345678900001",
    "degree": "BACHELOR",
    "education_form": "KUNDUZGI",
    "speciality": "Kompyuter ilmlari",
    "faculty": "AT fakulteti",
    "graduation_year": 2025,
    "gpa": "4.8",
    "university_id": "00000000-0000-0000-0000-000000000000",
}


@pytest.mark.asyncio
async def test_full_journey(client: AsyncClient, seed_users):
    """End-to-end: login → create diploma → verify → update → revoke → export → batch."""

    # ── 1. Admin login ──
    resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@blockdiploma.uz",
        "password": "Admin123!@#",
    })
    assert resp.status_code == 200
    admin_tokens = resp.json()["data"]
    admin_h = make_auth_headers(admin_tokens["access_token"])

    # ── 2. Refresh token ──
    resp = await client.post("/api/v1/auth/refresh", json={
        "refresh_token": admin_tokens["refresh_token"],
    })
    assert resp.status_code == 200

    # ── 3. Get current user /auth/me ──
    resp = await client.get("/api/v1/auth/me", headers=admin_h)
    assert resp.status_code == 200
    assert resp.json()["data"]["email"] == "admin@blockdiploma.uz"

    # ── 4. Create a user ──
    resp = await client.post("/api/v1/auth/users", headers=admin_h, json={
        "email": "journey_user@test.uz",
        "password": "JourneyUser123!@#",
        "full_name": "Journey User",
        "role": "MINISTRY",
    })
    assert resp.status_code == 201, resp.text

    # ── 5. List users ──
    resp = await client.get("/api/v1/auth/users", headers=admin_h)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 5  # seed + created

    # ── 6. Operator login ──
    resp = await client.post("/api/v1/auth/login", json={
        "email": "operator@buxdu.uz",
        "password": "Operator123!@#",
    })
    assert resp.status_code == 200
    op_h = make_auth_headers(resp.json()["data"]["access_token"])

    # ── 7. Create diploma ──
    resp = await client.post("/api/v1/diplomas", headers=op_h, json=DIPLOMA_BASE)
    assert resp.status_code == 201, resp.text
    diploma = resp.json()["data"]
    diploma_id = diploma["id"]
    diploma_hash = diploma.get("blockchain_diploma_hash")
    assert diploma["status"] == "PENDING"

    # ── 8. List diplomas ──
    resp = await client.get("/api/v1/diplomas", headers=op_h)
    assert resp.status_code == 200
    assert resp.json()["meta"]["total"] >= 1

    # ── 9. Get single diploma ──
    resp = await client.get(f"/api/v1/diplomas/{diploma_id}", headers=op_h)
    assert resp.status_code == 200
    assert resp.json()["data"]["diploma_number"] == "JJ 0000001"

    # ── 10. Update diploma ──
    resp = await client.patch(
        f"/api/v1/diplomas/{diploma_id}", headers=op_h,
        json={"gpa": "5.0"},
    )
    assert resp.status_code == 200, resp.text

    # ── 11. Get diploma history ──
    resp = await client.get(f"/api/v1/diplomas/{diploma_id}/history", headers=op_h)
    assert resp.status_code == 200

    # ── 12. Get QR code ──
    resp = await client.get(f"/api/v1/diplomas/{diploma_id}/qr", headers=op_h)
    assert resp.status_code == 200

    # ── 13. Verify by number (public) ──
    resp = await client.post("/api/v1/verify/by-number", json={
        "diploma_number": "JJ 0000001",
        "university_code": "BUXDU",
    })
    assert resp.status_code == 200, resp.text

    # ── 14. Verify by hash (public) ──
    if diploma_hash:
        resp = await client.post("/api/v1/verify/by-hash", json={
            "diploma_hash": diploma_hash,
        })
        assert resp.status_code == 200

        resp = await client.get(f"/api/v1/verify/{diploma_hash}")
        assert resp.status_code == 200

    # ── 15. Revoke diploma (uni_admin) ──
    resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@buxdu.uz",
        "password": "BuxDU123!@#",
    })
    ua_h = make_auth_headers(resp.json()["data"]["access_token"])

    resp = await client.post(
        f"/api/v1/diplomas/{diploma_id}/revoke", headers=ua_h,
        json={"reason": "Journey test revocation"},
    )
    assert resp.status_code == 200, resp.text

    # ── 16. Batch create ──
    batch_body = {
        "diplomas": [
            {**DIPLOMA_BASE, "diploma_number": "BB 0000011",
             "student_full_name": "Batch One"},
            {**DIPLOMA_BASE, "diploma_number": "BB 0000012",
             "student_full_name": "Batch Two"},
        ]
    }
    resp = await client.post("/api/v1/diplomas/batch", headers=op_h, json=batch_body)
    assert resp.status_code == 201, resp.text
    batch = resp.json()["data"]
    assert batch["total"] == 2
    assert batch["created"] >= 1

    # ── 17. Export JSON ──
    resp = await client.get("/api/v1/diplomas/export/json", headers=op_h)
    assert resp.status_code == 200

    # ── 18. Password change ──
    resp = await client.post("/api/v1/auth/change-password", headers=admin_h, json={
        "current_password": "Admin123!@#",
        "new_password": "Admin123!@#New",
    })
    assert resp.status_code == 200, resp.text

    # Login with new password
    resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@blockdiploma.uz",
        "password": "Admin123!@#New",
    })
    assert resp.status_code == 200

    # ── 19. Admin endpoints ──
    resp = await client.get("/api/v1/universities", headers=admin_h)
    assert resp.status_code == 200

    resp = await client.get("/api/v1/stats/public")
    assert resp.status_code == 200

    resp = await client.get("/api/v1/stats/admin", headers=admin_h)
    assert resp.status_code == 200

    resp = await client.get("/api/v1/admin/audit-logs", headers=admin_h)
    assert resp.status_code == 200
