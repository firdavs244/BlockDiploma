"""Tests for MockIPFSClient."""

import tempfile

import pytest
import pytest_asyncio

from app.services.ipfs.mock_client import MockIPFSClient


@pytest_asyncio.fixture
async def ipfs_client():
    with tempfile.TemporaryDirectory() as tmpdir:
        yield MockIPFSClient(tmpdir)


@pytest.mark.asyncio
async def test_upload_json(ipfs_client):
    result = await ipfs_client.upload_json({"key": "value"})
    assert result.cid.startswith("Qm")
    assert result.size > 0


@pytest.mark.asyncio
async def test_upload_json_with_name(ipfs_client):
    result = await ipfs_client.upload_json({"key": "value"}, name="test_doc")
    assert result.name == "test_doc"


@pytest.mark.asyncio
async def test_upload_json_deterministic(ipfs_client):
    r1 = await ipfs_client.upload_json({"a": 1})
    r2 = await ipfs_client.upload_json({"a": 1})
    assert r1.cid == r2.cid


@pytest.mark.asyncio
async def test_upload_json_different_data(ipfs_client):
    r1 = await ipfs_client.upload_json({"a": 1})
    r2 = await ipfs_client.upload_json({"a": 2})
    assert r1.cid != r2.cid


@pytest.mark.asyncio
async def test_get_json(ipfs_client):
    result = await ipfs_client.upload_json({"hello": "world"})
    data = await ipfs_client.get_json(result.cid)
    assert data == {"hello": "world"}


@pytest.mark.asyncio
async def test_get_json_not_found(ipfs_client):
    with pytest.raises(FileNotFoundError):
        await ipfs_client.get_json("QmNONEXISTENT")


@pytest.mark.asyncio
async def test_pin_exists_true(ipfs_client):
    result = await ipfs_client.upload_json({"pin": True})
    assert await ipfs_client.pin_exists(result.cid) is True


@pytest.mark.asyncio
async def test_pin_exists_false(ipfs_client):
    assert await ipfs_client.pin_exists("QmNOPE") is False


@pytest.mark.asyncio
async def test_upload_non_ascii(ipfs_client):
    result = await ipfs_client.upload_json({"name": "Ўзбекистон"})
    data = await ipfs_client.get_json(result.cid)
    assert data["name"] == "Ўзбекистон"


@pytest.mark.asyncio
async def test_upload_complex_data(ipfs_client):
    complex_data = {
        "diploma_number": "AA 1234567",
        "student": {"name": "Test", "pin": "12345678901234"},
        "grades": [4.5, 5.0, 3.8],
        "metadata": {"year": 2024},
    }
    result = await ipfs_client.upload_json(complex_data)
    retrieved = await ipfs_client.get_json(result.cid)
    assert retrieved == complex_data
