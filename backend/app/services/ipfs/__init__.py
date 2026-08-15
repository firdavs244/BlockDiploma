"""IPFS service for storing diploma metadata."""

from app.services.ipfs.base import BaseIPFSClient, IPFSResult
from app.services.ipfs.mock_client import MockIPFSClient

__all__ = [
    "BaseIPFSClient",
    "IPFSResult",
    "MockIPFSClient",
    "create_ipfs_client",
    "get_ipfs_client",
]


def create_ipfs_client() -> BaseIPFSClient:
    """Factory function returning the appropriate IPFS client."""
    from app.config import settings

    if settings.ENVIRONMENT == "production" and settings.IPFS_API_KEY:
        from app.services.ipfs.pinata_client import PinataIPFSClient
        return PinataIPFSClient(settings.IPFS_API_KEY, settings.IPFS_API_SECRET)
    return MockIPFSClient(settings.IPFS_STORAGE_DIR)


# Backward-compatible alias
get_ipfs_client = create_ipfs_client
