"""Tests for UniversityBlockchainOps."""

from unittest.mock import MagicMock

import pytest

from app.core.exceptions import BlockchainException
from app.services.blockchain.university_ops import UniversityBlockchainOps


def _make_ops():
    client = MagicMock()
    return UniversityBlockchainOps(client), client


class TestRegister:
    def test_success(self):
        ops, client = _make_ops()
        client.build_and_send_tx.return_value = {
            "tx_hash": "0xreg", "block_number": 1, "gas_used": 21000, "status": 1
        }
        result = ops.register("0x" + "a" * 40, "Test Uni", "0xMinAddr", "0xMinKey")
        assert result["tx_hash"] == "0xreg"

    def test_contract_error(self):
        ops, client = _make_ops()
        client.build_and_send_tx.side_effect = Exception("UniversityAlreadyRegistered()")
        with pytest.raises(Exception):
            ops.register("0x" + "a" * 40, "Test", "0xMinAddr", "0xMinKey")


class TestDeactivate:
    def test_success(self):
        ops, client = _make_ops()
        client.build_and_send_tx.return_value = {
            "tx_hash": "0xdeact", "block_number": 2, "gas_used": 20000, "status": 1
        }
        result = ops.deactivate("0x" + "a" * 40, "0xMinAddr", "0xMinKey")
        assert result["tx_hash"] == "0xdeact"


class TestReactivate:
    def test_success(self):
        ops, client = _make_ops()
        client.build_and_send_tx.return_value = {
            "tx_hash": "0xreact", "block_number": 3, "gas_used": 20000, "status": 1
        }
        result = ops.reactivate("0x" + "a" * 40, "0xMinAddr", "0xMinKey")
        assert result["tx_hash"] == "0xreact"


class TestGetInfo:
    def test_success(self):
        ops, client = _make_ops()
        client.contract.functions.getUniversity.return_value.call.return_value = (
            True, True, "Test Uni", 1700000000, 5
        )
        result = ops.get_info("0x" + "a" * 40)
        assert result["is_registered"] is True
        assert result["is_active"] is True
        assert result["name"] == "Test Uni"
        assert result["diploma_count"] == 5

    def test_error_raises(self):
        ops, client = _make_ops()
        client.contract.functions.getUniversity.return_value.call.side_effect = (
            Exception("network error")
        )
        with pytest.raises(BlockchainException, match="Get university info failed"):
            ops.get_info("0x" + "a" * 40)


class TestIsActive:
    def test_active(self):
        ops, client = _make_ops()
        client.contract.functions.getUniversity.return_value.call.return_value = (
            True, True, "Uni", 1700000000, 0
        )
        assert ops.is_active("0x" + "a" * 40) is True

    def test_inactive(self):
        ops, client = _make_ops()
        client.contract.functions.getUniversity.return_value.call.return_value = (
            True, False, "Uni", 1700000000, 0
        )
        assert ops.is_active("0x" + "a" * 40) is False


class TestGetTotal:
    def test_returns_count(self):
        ops, client = _make_ops()
        client.contract.functions.getTotalUniversities.return_value.call.return_value = 10
        assert ops.get_total() == 10


class TestGetDiplomaCount:
    def test_returns_count(self):
        ops, client = _make_ops()
        client.contract.functions.getUniversity.return_value.call.return_value = (
            True, True, "Uni", 1700000000, 7
        )
        assert ops.get_diploma_count("0x" + "a" * 40) == 7
