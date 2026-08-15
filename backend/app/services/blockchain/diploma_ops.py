"""Diploma-related blockchain operations."""

import logging

from web3 import Web3

from app.core.exceptions import BlockchainException
from app.services.blockchain.client import BlockchainClient
from app.services.blockchain.errors import parse_contract_error
from app.services.blockchain.types import DiplomaOnChain, TransactionResult

logger = logging.getLogger(__name__)


class DiplomaBlockchainOps:
    """Wraps all diploma-related smart contract function calls.

    All methods are synchronous — callers should wrap with asyncio.to_thread().
    """

    def __init__(self, client: BlockchainClient) -> None:
        self._client = client

    def issue(
        self,
        diploma_hash: bytes,
        ipfs_hash: str,
        university_address: str,
        university_private_key: str,
    ) -> TransactionResult:
        """Issue a diploma on the blockchain."""
        try:
            fn = self._client.contract.functions.issueDiploma(
                diploma_hash, ipfs_hash
            )
            return self._client.build_and_send_tx(
                fn, university_address, university_private_key
            )
        except BlockchainException:
            raise
        except Exception as e:
            raise parse_contract_error(e) from e

    def verify(self, diploma_hash: bytes) -> DiplomaOnChain:
        """Verify a diploma on the blockchain (view function, no gas)."""
        try:
            result = self._client.contract.functions.verifyDiploma(
                diploma_hash
            ).call()
            return DiplomaOnChain(
                exists=result[0],
                is_revoked=result[1],
                version=result[2],
                ipfs_hash=result[3],
                issued_by=result[4],
                issued_at=result[5],
            )
        except Exception as e:
            raise BlockchainException(
                code="BLOCKCHAIN_ERROR",
                message=f"Verify diploma failed: {e}",
            ) from e

    def revoke(
        self,
        diploma_hash: bytes,
        reason: str,
        caller_address: str,
        caller_private_key: str,
    ) -> TransactionResult:
        """Revoke a diploma on the blockchain."""
        try:
            fn = self._client.contract.functions.revokeDiploma(
                diploma_hash, reason
            )
            return self._client.build_and_send_tx(
                fn, caller_address, caller_private_key
            )
        except BlockchainException:
            raise
        except Exception as e:
            raise parse_contract_error(e) from e

    def update(
        self,
        diploma_hash: bytes,
        new_ipfs_hash: str,
        university_address: str,
        university_private_key: str,
    ) -> TransactionResult:
        """Update a diploma's IPFS hash on the blockchain."""
        try:
            fn = self._client.contract.functions.updateDiploma(
                diploma_hash, new_ipfs_hash
            )
            return self._client.build_and_send_tx(
                fn, university_address, university_private_key
            )
        except BlockchainException:
            raise
        except Exception as e:
            raise parse_contract_error(e) from e

    def exists(self, diploma_hash: bytes) -> bool:
        """Check if a diploma exists on the blockchain."""
        try:
            return self._client.contract.functions.diplomaExists(
                diploma_hash
            ).call()
        except Exception as e:
            raise BlockchainException(
                code="BLOCKCHAIN_ERROR",
                message=f"Diploma exists check failed: {e}",
            ) from e

    def get_total_diplomas(self) -> int:
        """Get total number of diplomas on the blockchain."""
        return self._client.contract.functions.getTotalDiplomas().call()

    def get_total_revoked(self) -> int:
        """Get total number of revoked diplomas."""
        return self._client.contract.functions.getTotalRevoked().call()
