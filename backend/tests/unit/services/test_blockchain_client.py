"""Tests for BlockchainClient."""

import json
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from app.core.exceptions import BlockchainException
from app.services.blockchain.client import BlockchainClient


def _deployment_data(contract_address="0x" + "a" * 40):
    """Minimal deployment JSON for testing."""
    return {
        "contracts": {
            "DiplomaRegistry": {
                "proxy": contract_address,
                "abi": [{"type": "function", "name": "test", "inputs": [], "outputs": []}],
            }
        },
        "accounts": {
            "deployer": {
                "address": "0x" + "1" * 40,
                "privateKey": "0x" + "f" * 64,
            },
            "ministry": {
                "address": "0x" + "2" * 40,
                "privateKey": "0x" + "e" * 64,
            },
        },
    }


class TestBlockchainClientInit:
    def test_not_initialized_by_default(self):
        client = BlockchainClient()
        assert client._initialized is False

    def test_initialize_missing_file_raises(self):
        client = BlockchainClient()
        with patch("app.services.blockchain.client.settings") as mock_settings:
            mock_settings.DEPLOYMENT_FILE_PATH = "/nonexistent/deploy.json"
            with pytest.raises(FileNotFoundError):
                client.initialize()

    def test_initialize_success(self):
        data = _deployment_data()
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as f:
            json.dump(data, f)
            f.flush()
            path = f.name

        client = BlockchainClient()
        with patch("app.services.blockchain.client.settings") as mock_settings:
            mock_settings.DEPLOYMENT_FILE_PATH = path
            mock_settings.BLOCKCHAIN_RPC_URL = "http://localhost:8545"
            client.initialize()

        assert client._initialized is True
        Path(path).unlink()


class TestGetAccountKey:
    def test_valid_role(self):
        client = BlockchainClient()
        client._accounts = _deployment_data()["accounts"]
        client._initialized = True

        addr, key = client.get_account_key("ministry")
        assert addr == "0x" + "2" * 40
        assert key == "0x" + "e" * 64

    def test_invalid_role_raises(self):
        client = BlockchainClient()
        client._accounts = {}
        client._initialized = True

        with pytest.raises(ValueError, match="No account found"):
            client.get_account_key("nonexistent")


class TestBuildAndSendTx:
    def test_success(self):
        client = BlockchainClient()
        client._initialized = True

        mock_w3 = MagicMock()
        mock_w3.eth.get_transaction_count.return_value = 0
        mock_w3.eth.account.sign_transaction.return_value = MagicMock(
            raw_transaction=b"signed"
        )
        mock_w3.eth.send_raw_transaction.return_value = b"\x01" * 32

        mock_receipt = MagicMock()
        mock_receipt.__getitem__ = lambda self, key: {"status": 1, "blockNumber": 42, "gasUsed": 21000}[key]
        mock_receipt.transactionHash = MagicMock(hex=lambda: "0x" + "ab" * 32)
        mock_receipt.blockNumber = 42
        mock_receipt.gasUsed = 21000
        mock_receipt.status = 1
        mock_w3.eth.wait_for_transaction_receipt.return_value = mock_receipt
        client._w3 = mock_w3

        with patch("app.services.blockchain.client.settings") as mock_settings:
            mock_settings.BLOCKCHAIN_GAS_LIMIT = 3000000
            mock_settings.BLOCKCHAIN_CHAIN_ID = 31337
            mock_settings.BLOCKCHAIN_TX_TIMEOUT = 120

            fn = MagicMock()
            fn.build_transaction.return_value = {"gas": 100}
            result = client.build_and_send_tx(fn, "0x" + "a" * 40, "0x" + "f" * 64)

        assert result["status"] == 1
        assert result["block_number"] == 42
        assert result["gas_used"] == 21000

    def test_failed_tx_raises(self):
        client = BlockchainClient()
        client._initialized = True

        mock_w3 = MagicMock()
        mock_w3.eth.get_transaction_count.return_value = 0
        mock_w3.eth.account.sign_transaction.return_value = MagicMock(
            raw_transaction=b"signed"
        )
        mock_w3.eth.send_raw_transaction.return_value = b"\x01" * 32
        mock_failed_receipt = MagicMock()
        mock_failed_receipt.__getitem__ = lambda self, key: {"status": 0}[key]
        mock_failed_receipt.transactionHash = MagicMock(hex=lambda: "0xfailed")
        mock_failed_receipt.status = 0
        mock_w3.eth.wait_for_transaction_receipt.return_value = mock_failed_receipt
        client._w3 = mock_w3

        with patch("app.services.blockchain.client.settings") as mock_settings:
            mock_settings.BLOCKCHAIN_GAS_LIMIT = 3000000
            mock_settings.BLOCKCHAIN_CHAIN_ID = 31337
            mock_settings.BLOCKCHAIN_TX_TIMEOUT = 120

            fn = MagicMock()
            fn.build_transaction.return_value = {"gas": 100}

            with pytest.raises(BlockchainException, match="Transaction failed"):
                client.build_and_send_tx(fn, "0x" + "a" * 40, "0x" + "f" * 64)
