"""Map Solidity custom errors to Python exceptions."""

import logging

from app.core.exceptions import (
    AlreadyExistsException,
    AuthorizationException,
    BlockchainException,
    NotFoundException,
    ValidationException,
)

logger = logging.getLogger(__name__)

# Mapping of Solidity revert reason substrings to Python exceptions
_ERROR_MAP: list[tuple[str, type[BlockchainException]]] = [
    ("DiplomaAlreadyExists", AlreadyExistsException),
    ("DiplomaNotFound", NotFoundException),
    ("DiplomaAlreadyRevoked", ValidationException),
    ("UniversityAlreadyRegistered", AlreadyExistsException),
    ("UniversityNotRegistered", NotFoundException),
    ("UniversityNotActive", ValidationException),
    ("NotDiplomaIssuer", AuthorizationException),
]


def parse_contract_error(error: Exception) -> BlockchainException:
    """Examine a web3 revert error and return the appropriate Python exception."""
    error_str = str(error)
    for pattern, exc_class in _ERROR_MAP:
        if pattern in error_str:
            return exc_class(
                code=pattern,
                message=f"Contract error: {pattern}",
            )
    logger.warning("Unmapped contract error: %s", error_str)
    return BlockchainException(
        code="CONTRACT_ERROR",
        message=f"Smart contract error: {error_str}",
    )
