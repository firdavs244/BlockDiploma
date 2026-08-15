"""String constants used throughout the BlockDiploma application."""


class AuditAction:
    """Audit log action names."""

    USER_LOGIN = "USER_LOGIN"
    USER_LOGOUT = "USER_LOGOUT"
    USER_TOKEN_REFRESH = "USER_TOKEN_REFRESH"
    DIPLOMA_ISSUED = "DIPLOMA_ISSUED"
    DIPLOMA_REVOKED = "DIPLOMA_REVOKED"
    DIPLOMA_UPDATED = "DIPLOMA_UPDATED"
    DIPLOMA_VERIFIED = "DIPLOMA_VERIFIED"
    UNIVERSITY_REGISTERED = "UNIVERSITY_REGISTERED"
    UNIVERSITY_DEACTIVATED = "UNIVERSITY_DEACTIVATED"
    UNIVERSITY_REACTIVATED = "UNIVERSITY_REACTIVATED"
    USER_CREATED = "USER_CREATED"


class EntityType:
    """Entity types for audit logs."""

    DIPLOMA = "DIPLOMA"
    UNIVERSITY = "UNIVERSITY"
    USER = "USER"


class UserRole:
    """User role string constants matching the database enum."""

    SUPER_ADMIN = "SUPER_ADMIN"
    MINISTRY = "MINISTRY"
    UNIVERSITY_ADMIN = "UNIVERSITY_ADMIN"
    UNIVERSITY_OPERATOR = "UNIVERSITY_OPERATOR"


class DiplomaStatus:
    """Diploma status constants."""

    PENDING = "PENDING"
    ACTIVE = "ACTIVE"
    REVOKED = "REVOKED"
    ARCHIVED = "ARCHIVED"


class VerificationResult:
    """Verification result constants."""

    FOUND = "FOUND"
    NOT_FOUND = "NOT_FOUND"
    REVOKED = "REVOKED"
