"""Mock IPFS client using local filesystem for development."""

import hashlib
import json
from pathlib import Path

from app.services.ipfs.base import BaseIPFSClient, IPFSResult


class MockIPFSClient(BaseIPFSClient):
    """IPFS client that stores files on local filesystem.

    Uses SHA-256 to generate fake CIDs that mimic real IPFS behavior.
    Suitable for development and testing.
    """

    def __init__(self, storage_dir: str = "/tmp/ipfs_mock") -> None:
        self._storage_dir = Path(storage_dir)
        self._storage_dir.mkdir(parents=True, exist_ok=True)

    def _compute_cid(self, data: bytes) -> str:
        """Compute a fake CID from data hash."""
        digest = hashlib.sha256(data).hexdigest()
        return f"Qm{digest[:44]}"

    def _path_for_cid(self, cid: str) -> Path:
        return self._storage_dir / f"{cid}.json"

    async def upload_json(self, data: dict, name: str = "") -> IPFSResult:
        """Upload JSON data to local filesystem. Return CID."""
        content = json.dumps(data, sort_keys=True, ensure_ascii=False).encode()
        cid = self._compute_cid(content)
        path = self._path_for_cid(cid)
        path.write_bytes(content)
        return IPFSResult(cid=cid, size=len(content), name=name)

    async def get_json(self, cid: str) -> dict:
        """Retrieve JSON data from local filesystem by CID."""
        path = self._path_for_cid(cid)
        if not path.exists():
            raise FileNotFoundError(f"IPFS content not found: {cid}")
        return json.loads(path.read_bytes())

    async def pin_exists(self, cid: str) -> bool:
        """Check if a file exists for the given CID."""
        return self._path_for_cid(cid).exists()
