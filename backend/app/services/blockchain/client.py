"""Blockchain client for Web3 connection and contract setup.

Reads deployment JSON (contract address, ABI, accounts) and provides
a shared Web3 + contract instance for the operation classes.
"""

import json
import logging
from pathlib import Path

from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware

from app.config import settings
from app.core.exceptions import BlockchainException
from app.services.blockchain.types import TransactionResult

logger = logging.getLogger(__name__)


class BlockchainClient:
    """Low-level blockchain connection manager.

    Loads deployment JSON, creates Web3 instance and contract object,
    and provides transaction building/signing helpers.
    """

    def __init__(self) -> None:
        self._w3: Web3 | None = None
        self._contract = None
        self._deployment: dict = {}
        self._accounts: dict[str, dict] = {}
        self._initialized = False
        self._init_error: str | None = None

    def initialize(self) -> None:
        """Load deployment file and connect to blockchain node."""
        try:
            deployment_path = Path(settings.DEPLOYMENT_FILE_PATH)
            if not deployment_path.exists():
                self._init_error = f"Deployment file not found: {deployment_path}"
                logger.warning(self._init_error)
                return

            with open(deployment_path) as f:
                self._deployment = json.load(f)

            self._w3 = Web3(Web3.HTTPProvider(settings.BLOCKCHAIN_RPC_URL))
            try:
                self._w3.middleware_onion.inject(
                    ExtraDataToPOAMiddleware, layer=0
                )
            except Exception:
                pass

            contract_info = self._deployment["contracts"]["DiplomaRegistry"]
            self._contract = self._w3.eth.contract(
                address=Web3.to_checksum_address(contract_info["proxy"]),
                abi=contract_info["abi"],
            )

            self._accounts = self._deployment.get("accounts", {})
            self._initialized = True
            self._init_error = None
            logger.info("Blockchain client initialized successfully")
        except Exception as exc:
            self._init_error = str(exc)
            logger.warning("Blockchain init failed: %s", exc)

    @property
    def is_available(self) -> bool:
        """Check if the blockchain client is properly initialized."""
        return self._initialized and self._contract is not None

    @property
    def w3(self) -> Web3:
        """Get the Web3 instance, initializing if needed."""
        if not self._initialized and not self._init_error:
            self.initialize()
        if self._w3 is None:
            raise BlockchainException(
                code="BLOCKCHAIN_UNAVAILABLE",
                message=f"Blockchain not available: {self._init_error}",
            )
        return self._w3

    @property
    def contract(self):
        """Get the contract instance, initializing if needed."""
        if not self._initialized and not self._init_error:
            self.initialize()
        if self._contract is None:
            raise BlockchainException(
                code="BLOCKCHAIN_UNAVAILABLE",
                message=f"Blockchain not available: {self._init_error}",
            )
        return self._contract

    @property
    def deployment(self) -> dict:
        """Get the full deployment data."""
        if not self._initialized and not self._init_error:
            self.initialize()
        return self._deployment

    def get_account_key(self, role: str) -> tuple[str, str]:
        """Return (address, private_key) for a role name from deployment."""
        account = self._accounts.get(role)
        if not account:
            raise ValueError(f"No account found for role: {role}")
        return account["address"], account["privateKey"]

    def build_and_send_tx(
        self, fn, from_address: str, private_key: str
    ) -> TransactionResult:
        """Build transaction, sign with private key, send, wait for receipt."""
        nonce = self.w3.eth.get_transaction_count(
            Web3.to_checksum_address(from_address)
        )
        tx = fn.build_transaction({
            "from": Web3.to_checksum_address(from_address),
            "nonce": nonce,
            "gas": settings.BLOCKCHAIN_GAS_LIMIT,
            "chainId": settings.BLOCKCHAIN_CHAIN_ID,
        })
        signed = self.w3.eth.account.sign_transaction(tx, private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(
            tx_hash, timeout=settings.BLOCKCHAIN_TX_TIMEOUT
        )
        if receipt["status"] != 1:
            raise BlockchainException(
                code="TX_FAILED",
                message=f"Transaction failed: {receipt.transactionHash.hex()}",
            )
        return TransactionResult(
            tx_hash=receipt.transactionHash.hex(),
            block_number=receipt.blockNumber,
            gas_used=receipt.gasUsed,
            status=receipt.status,
        )


# ─── Singleton ────────────────────────────────────────────────

_blockchain_client: BlockchainClient | None = None


def get_blockchain_client() -> BlockchainClient:
    """Return the singleton BlockchainClient instance."""
    global _blockchain_client
    if _blockchain_client is None:
        _blockchain_client = BlockchainClient()
    return _blockchain_client
