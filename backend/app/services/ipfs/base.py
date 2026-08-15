"""Abstract base class for IPFS clients."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class IPFSResult:
    """Result of an IPFS upload operation."""

    cid: str
    size: int
    name: str = ""


class BaseIPFSClient(ABC):
    """Abstract base for IPFS storage backends."""

    @abstractmethod
    async def upload_json(self, data: dict, name: str = "") -> IPFSResult:
        """Upload JSON data and return the CID."""

    @abstractmethod
    async def get_json(self, cid: str) -> dict:
        """Retrieve JSON data by CID."""

    @abstractmethod
    async def pin_exists(self, cid: str) -> bool:
        """Check if a pin exists."""
