class BlockDiplomaException(Exception):
    """Base exception for BlockDiploma application."""

    def __init__(
        self,
        code: str = "INTERNAL_ERROR",
        message: str = "An internal error occurred",
        status_code: int = 500,
        details: dict | None = None,
    ) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(message)


class NotFoundException(BlockDiplomaException):
    """Resource not found."""

    def __init__(
        self,
        code: str = "NOT_FOUND",
        message: str = "Resource not found",
        details: dict | None = None,
    ) -> None:
        super().__init__(code=code, message=message, status_code=404, details=details)


class AlreadyExistsException(BlockDiplomaException):
    """Resource already exists."""

    def __init__(
        self,
        code: str = "ALREADY_EXISTS",
        message: str = "Resource already exists",
        details: dict | None = None,
    ) -> None:
        super().__init__(code=code, message=message, status_code=409, details=details)


class AuthenticationException(BlockDiplomaException):
    """Authentication failed."""

    def __init__(
        self,
        code: str = "AUTHENTICATION_FAILED",
        message: str = "Authentication failed",
        details: dict | None = None,
    ) -> None:
        super().__init__(code=code, message=message, status_code=401, details=details)


class AuthorizationException(BlockDiplomaException):
    """Authorization failed."""

    def __init__(
        self,
        code: str = "AUTHORIZATION_FAILED",
        message: str = "You do not have permission to perform this action",
        details: dict | None = None,
    ) -> None:
        super().__init__(code=code, message=message, status_code=403, details=details)


class BlockchainException(BlockDiplomaException):
    """Blockchain operation failed."""

    def __init__(
        self,
        code: str = "BLOCKCHAIN_ERROR",
        message: str = "Blockchain operation failed",
        details: dict | None = None,
    ) -> None:
        super().__init__(code=code, message=message, status_code=502, details=details)


class ValidationException(BlockDiplomaException):
    """Validation error."""

    def __init__(
        self,
        code: str = "VALIDATION_ERROR",
        message: str = "Validation error",
        details: dict | None = None,
    ) -> None:
        super().__init__(code=code, message=message, status_code=422, details=details)


class RateLimitException(BlockDiplomaException):
    """Rate limit exceeded."""

    def __init__(
        self,
        code: str = "RATE_LIMIT_EXCEEDED",
        message: str = "Rate limit exceeded. Please try again later",
        details: dict | None = None,
    ) -> None:
        super().__init__(code=code, message=message, status_code=429, details=details)
