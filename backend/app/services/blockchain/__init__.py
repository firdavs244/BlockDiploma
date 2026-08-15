"""Blockchain service for interacting with the DiplomaRegistry smart contract."""

from app.services.blockchain.client import BlockchainClient
from app.services.blockchain.diploma_ops import DiplomaBlockchainOps
from app.services.blockchain.university_ops import UniversityBlockchainOps
from app.services.blockchain.types import (
    DiplomaOnChain,
    TransactionResult,
    UniversityOnChain,
)

__all__ = [
    "BlockchainClient",
    "DiplomaBlockchainOps",
    "UniversityBlockchainOps",
    "DiplomaOnChain",
    "TransactionResult",
    "UniversityOnChain",
]
