"""Tests for UniversityService."""

import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio

from app.core.exceptions import (
    AlreadyExistsException,
    BlockchainException,
    NotFoundException,
    ValidationException,
)
from app.schemas.university import UniversityCreate, UniversityUpdate
from app.services.university_service import UniversityService


def _mock_university(
    uid=None, code="TUIT", name="Test Uni", wallet=None, active=True
):
    uni = MagicMock()
    uni.id = uid or uuid.uuid4()
    uni.code = code
    uni.name = name
    uni.wallet_address = wallet
    uni.is_active = active
    return uni


@pytest_asyncio.fixture
async def uni_service():
    blockchain_ops = MagicMock()
    blockchain_ops._client = MagicMock()
    blockchain_ops._client.get_account_key.return_value = (
        "0x" + "2" * 40,
        "0x" + "e" * 64,
    )

    service = UniversityService(
        university_repo=AsyncMock(),
        audit_repo=AsyncMock(),
        blockchain_university_ops=blockchain_ops,
    )
    return service


class TestRegisterUniversity:
    @pytest.mark.asyncio
    async def test_success(self, uni_service):
        uni_service._university_repo.get_by_code.return_value = None
        mock_uni = _mock_university()
        uni_service._university_repo.create.return_value = mock_uni

        data = UniversityCreate(name="Test", code="TEST", address="Tashkent")
        result = await uni_service.register_university(data, uuid.uuid4())

        assert result == mock_uni
        uni_service._audit_repo.create_log.assert_called_once()

    @pytest.mark.asyncio
    async def test_code_exists(self, uni_service):
        uni_service._university_repo.get_by_code.return_value = _mock_university()

        data = UniversityCreate(name="Test", code="TUIT")
        with pytest.raises(AlreadyExistsException, match="code"):
            await uni_service.register_university(data, uuid.uuid4())

    @pytest.mark.asyncio
    async def test_wallet_taken(self, uni_service):
        uni_service._university_repo.get_by_code.return_value = None
        uni_service._university_repo.get_by_wallet_address.return_value = (
            _mock_university()
        )

        data = UniversityCreate(name="Test", code="NEW1")
        with pytest.raises(AlreadyExistsException, match="Wallet"):
            await uni_service.register_university(
                data, uuid.uuid4(), wallet_address="0x" + "a" * 40
            )

    @pytest.mark.asyncio
    async def test_with_blockchain_registration(self, uni_service):
        uni_service._university_repo.get_by_code.return_value = None
        uni_service._university_repo.get_by_wallet_address.return_value = None
        mock_uni = _mock_university()
        uni_service._university_repo.create.return_value = mock_uni

        data = UniversityCreate(name="Test", code="BC01")

        with patch(
            "app.services.university_service.asyncio.to_thread"
        ) as mock_thread:
            mock_thread.return_value = {
                "tx_hash": "0xreg", "block_number": 1,
                "gas_used": 21000, "status": 1,
            }
            result = await uni_service.register_university(
                data, uuid.uuid4(), wallet_address="0x" + "a" * 40
            )

        assert result == mock_uni

    @pytest.mark.asyncio
    async def test_blockchain_failure_still_creates(self, uni_service):
        uni_service._university_repo.get_by_code.return_value = None
        uni_service._university_repo.get_by_wallet_address.return_value = None
        mock_uni = _mock_university()
        uni_service._university_repo.create.return_value = mock_uni

        data = UniversityCreate(name="Test", code="BC02")

        with patch(
            "app.services.university_service.asyncio.to_thread"
        ) as mock_thread:
            mock_thread.side_effect = BlockchainException(
                code="ERROR", message="fail"
            )
            result = await uni_service.register_university(
                data, uuid.uuid4(), wallet_address="0x" + "a" * 40
            )

        assert result == mock_uni
        uni_service._university_repo.create.assert_called_once()


class TestDeactivateUniversity:
    @pytest.mark.asyncio
    async def test_success(self, uni_service):
        mock_uni = _mock_university(wallet="0x" + "a" * 40, active=True)
        deactivated = _mock_university(active=False)
        uni_service._university_repo.get_by_id.side_effect = [
            mock_uni, deactivated
        ]

        with patch(
            "app.services.university_service.asyncio.to_thread"
        ):
            result = await uni_service.deactivate_university(
                mock_uni.id, uuid.uuid4()
            )

        uni_service._university_repo.update.assert_called_once()
        uni_service._audit_repo.create_log.assert_called_once()

    @pytest.mark.asyncio
    async def test_not_found(self, uni_service):
        uni_service._university_repo.get_by_id.return_value = None
        with pytest.raises(NotFoundException):
            await uni_service.deactivate_university(uuid.uuid4(), uuid.uuid4())

    @pytest.mark.asyncio
    async def test_already_inactive(self, uni_service):
        mock_uni = _mock_university(active=False)
        uni_service._university_repo.get_by_id.return_value = mock_uni
        with pytest.raises(ValidationException, match="already inactive"):
            await uni_service.deactivate_university(mock_uni.id, uuid.uuid4())

    @pytest.mark.asyncio
    async def test_blockchain_fails_still_deactivates(self, uni_service):
        mock_uni = _mock_university(wallet="0x" + "a" * 40, active=True)
        deactivated = _mock_university(active=False)
        uni_service._university_repo.get_by_id.side_effect = [
            mock_uni, deactivated
        ]

        with patch(
            "app.services.university_service.asyncio.to_thread"
        ) as mock_thread:
            mock_thread.side_effect = BlockchainException(
                code="ERROR", message="fail"
            )
            await uni_service.deactivate_university(mock_uni.id, uuid.uuid4())

        uni_service._university_repo.update.assert_called_once()

    @pytest.mark.asyncio
    async def test_no_wallet_skips_blockchain(self, uni_service):
        mock_uni = _mock_university(wallet=None, active=True)
        deactivated = _mock_university(active=False)
        uni_service._university_repo.get_by_id.side_effect = [
            mock_uni, deactivated
        ]

        await uni_service.deactivate_university(mock_uni.id, uuid.uuid4())
        uni_service._university_repo.update.assert_called_once()


class TestReactivateUniversity:
    @pytest.mark.asyncio
    async def test_success(self, uni_service):
        mock_uni = _mock_university(wallet="0x" + "a" * 40, active=False)
        reactivated = _mock_university(active=True)
        uni_service._university_repo.get_by_id.side_effect = [
            mock_uni, reactivated
        ]

        with patch("app.services.university_service.asyncio.to_thread"):
            result = await uni_service.reactivate_university(
                mock_uni.id, uuid.uuid4()
            )

        uni_service._university_repo.update.assert_called_once()
        uni_service._audit_repo.create_log.assert_called_once()

    @pytest.mark.asyncio
    async def test_not_found(self, uni_service):
        uni_service._university_repo.get_by_id.return_value = None
        with pytest.raises(NotFoundException):
            await uni_service.reactivate_university(uuid.uuid4(), uuid.uuid4())

    @pytest.mark.asyncio
    async def test_already_active(self, uni_service):
        mock_uni = _mock_university(active=True)
        uni_service._university_repo.get_by_id.return_value = mock_uni
        with pytest.raises(ValidationException, match="already active"):
            await uni_service.reactivate_university(mock_uni.id, uuid.uuid4())


class TestGetUniversity:
    @pytest.mark.asyncio
    async def test_found(self, uni_service):
        mock_uni = _mock_university()
        uni_service._university_repo.get_by_id.return_value = mock_uni
        result = await uni_service.get_university(mock_uni.id)
        assert result == mock_uni

    @pytest.mark.asyncio
    async def test_not_found(self, uni_service):
        uni_service._university_repo.get_by_id.return_value = None
        result = await uni_service.get_university(uuid.uuid4())
        assert result is None


class TestGetUniversityByCode:
    @pytest.mark.asyncio
    async def test_found(self, uni_service):
        mock_uni = _mock_university(code="ABC")
        uni_service._university_repo.get_by_code.return_value = mock_uni
        result = await uni_service.get_university_by_code("ABC")
        assert result.code == "ABC"

    @pytest.mark.asyncio
    async def test_not_found(self, uni_service):
        uni_service._university_repo.get_by_code.return_value = None
        result = await uni_service.get_university_by_code("NOPE")
        assert result is None


class TestListUniversities:
    @pytest.mark.asyncio
    async def test_all(self, uni_service):
        uni_service._university_repo.get_all.return_value = [
            MagicMock(), MagicMock()
        ]
        uni_service._university_repo.count.return_value = 2
        items, total = await uni_service.list_universities()
        assert len(items) == 2
        assert total == 2

    @pytest.mark.asyncio
    async def test_active_only(self, uni_service):
        uni_service._university_repo.get_active.return_value = [MagicMock()]
        uni_service._university_repo.count.return_value = 1
        items, total = await uni_service.list_universities(active_only=True)
        assert len(items) == 1
        uni_service._university_repo.get_active.assert_called_once()


class TestGetBlockchainStats:
    @pytest.mark.asyncio
    async def test_success(self, uni_service):
        mock_uni = _mock_university(wallet="0x" + "a" * 40)
        uni_service._university_repo.get_by_id.return_value = mock_uni

        with patch(
            "app.services.university_service.asyncio.to_thread"
        ) as mock_thread:
            mock_thread.return_value = {
                "is_registered": True, "is_active": True,
                "name": "Test", "registered_at": 1700000000,
                "diploma_count": 5,
            }
            stats = await uni_service.get_blockchain_stats(mock_uni.id)

        assert stats["blockchain_diploma_count"] == 5
        assert stats["blockchain_active"] is True

    @pytest.mark.asyncio
    async def test_not_found(self, uni_service):
        uni_service._university_repo.get_by_id.return_value = None
        with pytest.raises(NotFoundException):
            await uni_service.get_blockchain_stats(uuid.uuid4())

    @pytest.mark.asyncio
    async def test_blockchain_error(self, uni_service):
        mock_uni = _mock_university(wallet="0x" + "a" * 40)
        uni_service._university_repo.get_by_id.return_value = mock_uni

        with patch(
            "app.services.university_service.asyncio.to_thread"
        ) as mock_thread:
            mock_thread.side_effect = BlockchainException(
                code="ERROR", message="fail"
            )
            stats = await uni_service.get_blockchain_stats(mock_uni.id)

        assert "blockchain_error" in stats

    @pytest.mark.asyncio
    async def test_no_wallet(self, uni_service):
        mock_uni = _mock_university(wallet=None)
        uni_service._university_repo.get_by_id.return_value = mock_uni
        stats = await uni_service.get_blockchain_stats(mock_uni.id)
        assert "blockchain_diploma_count" not in stats
