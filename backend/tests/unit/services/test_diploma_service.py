"""Tests for DiplomaService."""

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
from app.models.diploma import DiplomaStatus
from app.schemas.diploma import DiplomaCreate, DiplomaUpdate
from app.services.diploma_service import DiplomaService
from app.services.ipfs.base import IPFSResult


def _diploma_create_data(university_id: uuid.UUID) -> DiplomaCreate:
    return DiplomaCreate(
        diploma_number="AA 1234567",
        diploma_serial="AB",
        student_full_name="Test Student",
        student_pin="12345678901234",
        degree="BACHELOR",
        education_form="KUNDUZGI",
        speciality="Computer Science",
        faculty="IT",
        graduation_year=2024,
        university_id=university_id,
    )


def _mock_university(uid=None, code="TUIT", name="Test Uni", wallet=None, active=True):
    uni = MagicMock()
    uni.id = uid or uuid.uuid4()
    uni.code = code
    uni.name = name
    uni.wallet_address = wallet
    uni.is_active = active
    return uni


def _mock_diploma(
    did=None, status=DiplomaStatus.ACTIVE, blockchain_hash=None, number="AA 1234567"
):
    d = MagicMock()
    d.id = did or uuid.uuid4()
    d.status = status
    d.blockchain_diploma_hash = blockchain_hash
    d.diploma_number = number
    d.student_full_name = "Test Student"
    d.degree = "BACHELOR"
    d.speciality = "CS"
    d.graduation_year = 2024
    d.university = _mock_university(wallet="0x" + "a" * 40)
    d.versions = []
    return d


@pytest_asyncio.fixture
async def diploma_service():
    service = DiplomaService(
        diploma_repo=AsyncMock(),
        university_repo=AsyncMock(),
        audit_repo=AsyncMock(),
        verification_repo=AsyncMock(),
        blockchain_diploma_ops=MagicMock(),
        ipfs_client=AsyncMock(),
    )
    return service


class TestIssueDiploma:
    @pytest.mark.asyncio
    async def test_success(self, diploma_service):
        uni = _mock_university(wallet="0x" + "a" * 40)
        diploma_service._university_repo.get_by_id.return_value = uni
        diploma_service._diploma_repo.get_by_number_and_university.return_value = None

        mock_diploma = MagicMock()
        mock_diploma.id = uuid.uuid4()
        diploma_service._diploma_repo.create.return_value = mock_diploma

        diploma_service._ipfs.upload_json.return_value = IPFSResult(
            cid="QmTest", size=100
        )
        diploma_service._blockchain.issue.return_value = {
            "tx_hash": "0xtxhash", "block_number": 1, "gas_used": 21000, "status": 1
        }
        diploma_service._blockchain._client = MagicMock()
        diploma_service._blockchain._client.deployment = {
            "accounts": {
                "university": {
                    "address": "0x" + "a" * 40,
                    "privateKey": "0x" + "f" * 64,
                }
            }
        }

        user_id = uuid.uuid4()
        data = _diploma_create_data(uni.id)

        with patch("app.services.diploma_service.asyncio.to_thread") as mock_thread:
            mock_thread.return_value = {
                "tx_hash": "0xtxhash", "block_number": 1,
                "gas_used": 21000, "status": 1,
            }
            result = await diploma_service.issue_diploma(data, user_id)

        assert result is not None
        diploma_service._audit_repo.create_log.assert_called_once()

    @pytest.mark.asyncio
    async def test_invalid_diploma_number(self, diploma_service):
        data = _diploma_create_data(uuid.uuid4())
        data.diploma_number = "INVALID"

        with pytest.raises(ValidationException, match="format"):
            await diploma_service.issue_diploma(data, uuid.uuid4())

    @pytest.mark.asyncio
    async def test_university_not_found(self, diploma_service):
        diploma_service._university_repo.get_by_id.return_value = None
        data = _diploma_create_data(uuid.uuid4())

        with pytest.raises(NotFoundException, match="University"):
            await diploma_service.issue_diploma(data, uuid.uuid4())

    @pytest.mark.asyncio
    async def test_university_inactive(self, diploma_service):
        uni = _mock_university(active=False)
        diploma_service._university_repo.get_by_id.return_value = uni
        data = _diploma_create_data(uni.id)

        with pytest.raises(ValidationException, match="not active"):
            await diploma_service.issue_diploma(data, uuid.uuid4())

    @pytest.mark.asyncio
    async def test_already_exists(self, diploma_service):
        uni = _mock_university()
        diploma_service._university_repo.get_by_id.return_value = uni
        diploma_service._diploma_repo.get_by_number_and_university.return_value = (
            MagicMock()
        )

        data = _diploma_create_data(uni.id)
        with pytest.raises(AlreadyExistsException):
            await diploma_service.issue_diploma(data, uuid.uuid4())

    @pytest.mark.asyncio
    async def test_blockchain_failure_keeps_pending(self, diploma_service):
        uni = _mock_university(wallet="0x" + "a" * 40)
        diploma_service._university_repo.get_by_id.return_value = uni
        diploma_service._diploma_repo.get_by_number_and_university.return_value = None

        mock_diploma = MagicMock()
        mock_diploma.id = uuid.uuid4()
        diploma_service._diploma_repo.create.return_value = mock_diploma

        diploma_service._ipfs.upload_json.return_value = IPFSResult(
            cid="QmTest", size=100
        )
        diploma_service._blockchain._client = MagicMock()
        diploma_service._blockchain._client.deployment = {
            "accounts": {
                "university": {
                    "address": "0x" + "a" * 40,
                    "privateKey": "0x" + "f" * 64,
                }
            }
        }

        data = _diploma_create_data(uni.id)

        with patch("app.services.diploma_service.asyncio.to_thread") as mock_thread:
            mock_thread.side_effect = BlockchainException(
                code="ERROR", message="fail"
            )
            result = await diploma_service.issue_diploma(data, uuid.uuid4())

        # The diploma should still be created (status=PENDING)
        diploma_service._diploma_repo.create.assert_called_once()
        call_kwargs = diploma_service._diploma_repo.create.call_args[1]
        assert call_kwargs["status"] == DiplomaStatus.PENDING
        assert call_kwargs["blockchain_tx_hash"] is None


class TestVerifyDiploma:
    @pytest.mark.asyncio
    async def test_found_on_blockchain(self, diploma_service):
        blockchain_data = {
            "exists": True, "is_revoked": False, "version": 1,
            "ipfs_hash": "QmTest", "issued_by": "0x" + "a" * 40,
            "issued_at": 1700000000,
        }
        mock_db = _mock_diploma()
        diploma_service._diploma_repo.get_by_blockchain_hash.return_value = mock_db

        with patch("app.services.diploma_service.asyncio.to_thread") as mock_thread:
            mock_thread.return_value = blockchain_data
            result = await diploma_service.verify_diploma("AA 1234567", "TUIT")

        assert result["found"] is True
        assert result["is_revoked"] is False
        diploma_service._verification_repo.create_log.assert_called_once()

    @pytest.mark.asyncio
    async def test_revoked_on_blockchain(self, diploma_service):
        blockchain_data = {
            "exists": True, "is_revoked": True, "version": 1,
            "ipfs_hash": "QmTest", "issued_by": "0x" + "a" * 40,
            "issued_at": 1700000000,
        }
        diploma_service._diploma_repo.get_by_blockchain_hash.return_value = None

        with patch("app.services.diploma_service.asyncio.to_thread") as mock_thread:
            mock_thread.return_value = blockchain_data
            result = await diploma_service.verify_diploma("AA 1234567", "TUIT")

        assert result["found"] is True
        assert result["is_revoked"] is True

    @pytest.mark.asyncio
    async def test_not_found(self, diploma_service):
        blockchain_data = {
            "exists": False, "is_revoked": False, "version": 0,
            "ipfs_hash": "", "issued_by": "0x" + "0" * 40, "issued_at": 0,
        }
        diploma_service._diploma_repo.get_by_blockchain_hash.return_value = None

        with patch("app.services.diploma_service.asyncio.to_thread") as mock_thread:
            mock_thread.return_value = blockchain_data
            result = await diploma_service.verify_diploma("ZZ 9999999", "NONE")

        assert result["found"] is False

    @pytest.mark.asyncio
    async def test_blockchain_fails_fallback_db(self, diploma_service):
        mock_db = _mock_diploma(status=DiplomaStatus.ACTIVE)
        diploma_service._diploma_repo.get_by_blockchain_hash.return_value = mock_db

        with patch("app.services.diploma_service.asyncio.to_thread") as mock_thread:
            mock_thread.side_effect = BlockchainException(
                code="ERROR", message="fail"
            )
            result = await diploma_service.verify_diploma("AA 1234567", "TUIT")

        assert result["found"] is True
        assert result["is_revoked"] is False


class TestVerifyByHash:
    @pytest.mark.asyncio
    async def test_verify_by_hash(self, diploma_service):
        blockchain_data = {
            "exists": True, "is_revoked": False, "version": 1,
            "ipfs_hash": "QmTest", "issued_by": "0x" + "a" * 40,
            "issued_at": 1700000000,
        }
        diploma_service._diploma_repo.get_by_blockchain_hash.return_value = (
            _mock_diploma()
        )

        with patch("app.services.diploma_service.asyncio.to_thread") as mock_thread:
            mock_thread.return_value = blockchain_data
            result = await diploma_service.verify_by_hash("0x" + "ab" * 32)

        assert result["found"] is True


class TestRevokeDiploma:
    @pytest.mark.asyncio
    async def test_success(self, diploma_service):
        mock_d = _mock_diploma(blockchain_hash="0x" + "ab" * 32)
        revoked = _mock_diploma(status=DiplomaStatus.REVOKED)
        diploma_service._diploma_repo.get_by_id.side_effect = [mock_d, revoked]

        with patch("app.services.diploma_service.asyncio.to_thread"):
            result = await diploma_service.revoke_diploma(
                mock_d.id, "fraud", uuid.uuid4()
            )

        diploma_service._diploma_repo.update.assert_called_once()
        diploma_service._audit_repo.create_log.assert_called_once()

    @pytest.mark.asyncio
    async def test_not_found(self, diploma_service):
        diploma_service._diploma_repo.get_by_id.return_value = None
        with pytest.raises(NotFoundException):
            await diploma_service.revoke_diploma(uuid.uuid4(), "reason", uuid.uuid4())

    @pytest.mark.asyncio
    async def test_already_revoked(self, diploma_service):
        mock_d = _mock_diploma(status=DiplomaStatus.REVOKED)
        diploma_service._diploma_repo.get_by_id.return_value = mock_d
        with pytest.raises(ValidationException, match="already revoked"):
            await diploma_service.revoke_diploma(mock_d.id, "reason", uuid.uuid4())

    @pytest.mark.asyncio
    async def test_blockchain_failure_still_revokes_db(self, diploma_service):
        mock_d = _mock_diploma(blockchain_hash="0x" + "ab" * 32)
        revoked = _mock_diploma(status=DiplomaStatus.REVOKED)
        diploma_service._diploma_repo.get_by_id.side_effect = [mock_d, revoked]

        with patch("app.services.diploma_service.asyncio.to_thread") as mock_thread:
            mock_thread.side_effect = BlockchainException(
                code="ERROR", message="fail"
            )
            await diploma_service.revoke_diploma(mock_d.id, "reason", uuid.uuid4())

        diploma_service._diploma_repo.update.assert_called_once()


class TestUpdateDiploma:
    @pytest.mark.asyncio
    async def test_success(self, diploma_service):
        mock_d = _mock_diploma()
        diploma_service._diploma_repo.get_by_id.return_value = mock_d
        diploma_service._diploma_repo.update.return_value = mock_d

        data = DiplomaUpdate(student_full_name="New Name")
        result = await diploma_service.update_diploma(mock_d.id, data, uuid.uuid4())

        assert result is not None
        diploma_service._audit_repo.create_log.assert_called_once()

    @pytest.mark.asyncio
    async def test_not_found(self, diploma_service):
        diploma_service._diploma_repo.get_by_id.return_value = None
        data = DiplomaUpdate(student_full_name="New Name")
        with pytest.raises(NotFoundException):
            await diploma_service.update_diploma(uuid.uuid4(), data, uuid.uuid4())

    @pytest.mark.asyncio
    async def test_revoked_diploma(self, diploma_service):
        mock_d = _mock_diploma(status=DiplomaStatus.REVOKED)
        diploma_service._diploma_repo.get_by_id.return_value = mock_d
        data = DiplomaUpdate(student_full_name="New Name")
        with pytest.raises(ValidationException, match="revoked"):
            await diploma_service.update_diploma(mock_d.id, data, uuid.uuid4())

    @pytest.mark.asyncio
    async def test_no_changes(self, diploma_service):
        mock_d = _mock_diploma()
        diploma_service._diploma_repo.get_by_id.return_value = mock_d
        data = DiplomaUpdate()
        result = await diploma_service.update_diploma(mock_d.id, data, uuid.uuid4())
        assert result == mock_d
        diploma_service._diploma_repo.update.assert_not_called()


class TestGetDiploma:
    @pytest.mark.asyncio
    async def test_found(self, diploma_service):
        mock_d = _mock_diploma()
        diploma_service._diploma_repo.get_by_id.return_value = mock_d
        result = await diploma_service.get_diploma(mock_d.id)
        assert result == mock_d

    @pytest.mark.asyncio
    async def test_not_found(self, diploma_service):
        diploma_service._diploma_repo.get_by_id.return_value = None
        result = await diploma_service.get_diploma(uuid.uuid4())
        assert result is None


class TestListDiplomas:
    @pytest.mark.asyncio
    async def test_all(self, diploma_service):
        diploma_service._diploma_repo.get_all.return_value = [MagicMock(), MagicMock()]
        diploma_service._diploma_repo.count.return_value = 2
        items, total = await diploma_service.list_diplomas()
        assert len(items) == 2
        assert total == 2

    @pytest.mark.asyncio
    async def test_by_university(self, diploma_service):
        uid = uuid.uuid4()
        diploma_service._diploma_repo.get_by_university.return_value = [MagicMock()]
        diploma_service._diploma_repo.count_by_university.return_value = 1
        items, total = await diploma_service.list_diplomas(university_id=uid)
        assert len(items) == 1
        assert total == 1


class TestGetDiplomaHistory:
    @pytest.mark.asyncio
    async def test_with_versions(self, diploma_service):
        mock_d = _mock_diploma()
        mock_d.versions = [MagicMock(), MagicMock()]
        diploma_service._diploma_repo.get_by_id.return_value = mock_d
        result = await diploma_service.get_diploma_history(mock_d.id)
        assert len(result) == 2

    @pytest.mark.asyncio
    async def test_not_found(self, diploma_service):
        diploma_service._diploma_repo.get_by_id.return_value = None
        with pytest.raises(NotFoundException):
            await diploma_service.get_diploma_history(uuid.uuid4())
