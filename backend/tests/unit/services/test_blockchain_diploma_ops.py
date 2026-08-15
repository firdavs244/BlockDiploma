"""Tests for DiplomaBlockchainOps."""

from unittest.mock import MagicMock

import pytest

from app.core.exceptions import AlreadyExistsException, BlockchainException
from app.services.blockchain.diploma_ops import DiplomaBlockchainOps


def _make_ops():
    client = MagicMock()
    return DiplomaBlockchainOps(client), client


class TestIssue:
    def test_success(self):
        ops, client = _make_ops()
        client.build_and_send_tx.return_value = {
            "tx_hash": "0xabc", "block_number": 1, "gas_used": 21000, "status": 1
        }
        result = ops.issue(b"\x00" * 32, "QmHash", "0xAddr", "0xKey")
        assert result["tx_hash"] == "0xabc"
        client.build_and_send_tx.assert_called_once()

    def test_contract_error_mapped(self):
        ops, client = _make_ops()
        client.contract.functions.issueDiploma.return_value.build_transaction.side_effect = (
            Exception("DiplomaAlreadyExists()")
        )
        # build_and_send_tx won't be called; the error happens in the fn builder
        # Actually, the issue method calls contract.functions.issueDiploma(...) 
        # then passes fn to build_and_send_tx. Simulating the error from build_and_send_tx:
        client.build_and_send_tx.side_effect = Exception("DiplomaAlreadyExists()")
        with pytest.raises(AlreadyExistsException):
            ops.issue(b"\x00" * 32, "QmHash", "0xAddr", "0xKey")

    def test_blockchain_exception_reraise(self):
        ops, client = _make_ops()
        client.build_and_send_tx.side_effect = BlockchainException(
            code="TX_FAILED", message="fail"
        )
        with pytest.raises(BlockchainException):
            ops.issue(b"\x00" * 32, "QmHash", "0xAddr", "0xKey")


class TestVerify:
    def test_success(self):
        ops, client = _make_ops()
        client.contract.functions.verifyDiploma.return_value.call.return_value = (
            True, False, 1, "QmHash", "0x" + "b" * 40, 1700000000
        )
        result = ops.verify(b"\x00" * 32)
        assert result["exists"] is True
        assert result["is_revoked"] is False
        assert result["version"] == 1
        assert result["ipfs_hash"] == "QmHash"

    def test_not_found(self):
        ops, client = _make_ops()
        client.contract.functions.verifyDiploma.return_value.call.return_value = (
            False, False, 0, "", "0x" + "0" * 40, 0
        )
        result = ops.verify(b"\x00" * 32)
        assert result["exists"] is False

    def test_error_raises_blockchain_exception(self):
        ops, client = _make_ops()
        client.contract.functions.verifyDiploma.return_value.call.side_effect = (
            Exception("network error")
        )
        with pytest.raises(BlockchainException, match="Verify diploma failed"):
            ops.verify(b"\x00" * 32)


class TestRevoke:
    def test_success(self):
        ops, client = _make_ops()
        client.build_and_send_tx.return_value = {
            "tx_hash": "0xrev", "block_number": 2, "gas_used": 30000, "status": 1
        }
        result = ops.revoke(b"\x00" * 32, "fraud", "0xAddr", "0xKey")
        assert result["tx_hash"] == "0xrev"


class TestUpdate:
    def test_success(self):
        ops, client = _make_ops()
        client.build_and_send_tx.return_value = {
            "tx_hash": "0xupd", "block_number": 3, "gas_used": 25000, "status": 1
        }
        result = ops.update(b"\x00" * 32, "QmNew", "0xAddr", "0xKey")
        assert result["tx_hash"] == "0xupd"


class TestExists:
    def test_true(self):
        ops, client = _make_ops()
        client.contract.functions.diplomaExists.return_value.call.return_value = True
        assert ops.exists(b"\x00" * 32) is True

    def test_false(self):
        ops, client = _make_ops()
        client.contract.functions.diplomaExists.return_value.call.return_value = False
        assert ops.exists(b"\x00" * 32) is False

    def test_error_raises(self):
        ops, client = _make_ops()
        client.contract.functions.diplomaExists.return_value.call.side_effect = (
            Exception("err")
        )
        with pytest.raises(BlockchainException):
            ops.exists(b"\x00" * 32)


class TestStats:
    def test_get_total_diplomas(self):
        ops, client = _make_ops()
        client.contract.functions.getTotalDiplomas.return_value.call.return_value = 42
        assert ops.get_total_diplomas() == 42

    def test_get_total_revoked(self):
        ops, client = _make_ops()
        client.contract.functions.getTotalRevoked.return_value.call.return_value = 3
        assert ops.get_total_revoked() == 3
