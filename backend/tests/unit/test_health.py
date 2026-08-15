import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_returns_200(client: AsyncClient) -> None:
    """Test that /health returns 200 with correct format."""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "1.0.0"


@pytest.mark.asyncio
async def test_health_contains_required_fields(client: AsyncClient) -> None:
    """Test that /health response contains all required fields."""
    response = await client.get("/api/v1/health")
    data = response.json()
    assert "status" in data
    assert "version" in data


@pytest.mark.asyncio
async def test_ready_returns_200(client: AsyncClient) -> None:
    """Test that /ready returns 200 when services are up."""
    response = await client.get("/api/v1/ready")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "checks" in data
