"""Import all models so SQLAlchemy can resolve relationships."""

from app.models.audit_log import AuditLog  # noqa: F401
from app.models.diploma import Diploma  # noqa: F401
from app.models.diploma_version import DiplomaVersion  # noqa: F401
from app.models.university import University  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.verification_log import VerificationLog  # noqa: F401
