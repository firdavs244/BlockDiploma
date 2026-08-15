"""Pinata IPFS client stub for production use."""

import logging

from app.services.ipfs.base import BaseIPFSClient, IPFSResult

logger = logging.getLogger(__name__)

_NOT_IMPLEMENTED_MSG = (
    "Pinata integration not yet implemented. Use MockIPFSClient for development."
)


class PinataIPFSClient(BaseIPFSClient):
    """IPFS client using Pinata API.

    Stub implementation — will be fully implemented when Pinata integration
    is configured in a future sprint.
    """

    def __init__(self, api_key: str, api_secret: str) -> None:
        self._api_key = api_key
        self._api_secret = api_secret

    async def upload_json(self, data: dict, name: str = "") -> IPFSResult:
        # TODO: POST to https://api.pinata.cloud/pinning/pinJSONToIPFS
        raise NotImplementedError(_NOT_IMPLEMENTED_MSG)

    async def get_json(self, cid: str) -> dict:
        # TODO: GET from IPFS gateway https://gateway.pinata.cloud/ipfs/{cid}
        raise NotImplementedError(_NOT_IMPLEMENTED_MSG)

    async def pin_exists(self, cid: str) -> bool:
        # TODO: GET https://api.pinata.cloud/data/pinList?hashContains={cid}
        raise NotImplementedError(_NOT_IMPLEMENTED_MSG)
