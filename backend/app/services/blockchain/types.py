"""TypedDict definitions for blockchain data structures."""

from typing import TypedDict


class DiplomaOnChain(TypedDict):
    """Diploma record returned from the blockchain."""

    exists: bool
    is_revoked: bool
    version: int
    ipfs_hash: str
    issued_by: str  # wallet address
    issued_at: int  # unix timestamp


class UniversityOnChain(TypedDict):
    """University record returned from the blockchain."""

    is_registered: bool
    is_active: bool
    name: str
    registered_at: int
    diploma_count: int


class TransactionResult(TypedDict):
    """Result of a blockchain write transaction."""

    tx_hash: str
    block_number: int
    gas_used: int
    status: int  # 1 = success, 0 = failure
