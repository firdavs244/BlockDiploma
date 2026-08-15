"""University-related blockchain operations."""

import logging

from web3 import Web3

from app.core.exceptions import BlockchainException
from app.services.blockchain.client import BlockchainClient
from app.services.blockchain.errors import parse_contract_error
from app.services.blockchain.types import TransactionResult, UniversityOnChain

logger = logging.getLogger(__name__)


class UniversityBlockchainOps:
    """Wraps all university-related smart contract function calls.

    All methods are synchronous — callers should wrap with asyncio.to_thread().
    """

    def __init__(self, client: BlockchainClient) -> None:
        self._client = client

    def register(
        self,
        wallet_address: str,
        name: str,
        ministry_address: str,
        ministry_private_key: str,
    ) -> TransactionResult:
        """Register a university on the blockchain."""
        try:
            fn = self._client.contract.functions.registerUniversity(
                Web3.to_checksum_address(wallet_address), name
            )
            return self._client.build_and_send_tx(
                fn, ministry_address, ministry_private_key
            )
        except BlockchainException:
            raise
        except Exception as e:
            raise parse_contract_error(e) from e

    def deactivate(
        self,
        wallet_address: str,
        ministry_address: str,
        ministry_private_key: str,
    ) -> TransactionResult:
        """Deactivate a university on the blockchain."""
        try:
            fn = self._client.contract.functions.deactivateUniversity(
                Web3.to_checksum_address(wallet_address)
            )
            return self._client.build_and_send_tx(
                fn, ministry_address, ministry_private_key
            )
        except BlockchainException:
            raise
        except Exception as e:
            raise parse_contract_error(e) from e

    def reactivate(
        self,
        wallet_address: str,
        ministry_address: str,
        ministry_private_key: str,
    ) -> TransactionResult:
        """Reactivate a university on the blockchain."""
        try:
            fn = self._client.contract.functions.reactivateUniversity(
                Web3.to_checksum_address(wallet_address)
            )
            return self._client.build_and_send_tx(
                fn, ministry_address, ministry_private_key
            )
        except BlockchainException:
            raise
        except Exception as e:
            raise parse_contract_error(e) from e

    def get_info(self, wallet_address: str) -> UniversityOnChain:
        """Get university info from the blockchain (view function)."""
        try:
            result = self._client.contract.functions.getUniversity(
                Web3.to_checksum_address(wallet_address)
            ).call()
            return UniversityOnChain(
                is_registered=result[0],
                is_active=result[1],
                name=result[2],
                registered_at=result[3],
                diploma_count=result[4],
            )
        except Exception as e:
            raise BlockchainException(
                code="BLOCKCHAIN_ERROR",
                message=f"Get university info failed: {e}",
            ) from e

    def is_active(self, wallet_address: str) -> bool:
        """Check if a university is active on the blockchain."""
        info = self.get_info(wallet_address)
        return info["is_active"]

    def get_total(self) -> int:
        """Get total number of registered universities."""
        return self._client.contract.functions.getTotalUniversities().call()

    def get_diploma_count(self, wallet_address: str) -> int:
        """Get the number of diplomas issued by a university."""
        info = self.get_info(wallet_address)
        return info["diploma_count"]
