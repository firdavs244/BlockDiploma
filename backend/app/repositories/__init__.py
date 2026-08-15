from app.repositories.base import BaseRepository
from app.repositories.audit_log_repo import AuditLogRepository
from app.repositories.diploma_repo import DiplomaRepository
from app.repositories.university_repo import UniversityRepository
from app.repositories.user_repo import UserRepository
from app.repositories.verification_log_repo import VerificationLogRepository

__all__ = [
    "BaseRepository",
    "AuditLogRepository",
    "DiplomaRepository",
    "UniversityRepository",
    "UserRepository",
    "VerificationLogRepository",
]
