from sqlalchemy import Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class VerificationLog(TimestampMixin, Base):
    """Log of diploma verification attempts."""

    __tablename__ = "verification_logs"

    diploma_number: Mapped[str] = mapped_column(String(100), nullable=False)
    verification_method: Mapped[str] = mapped_column(String(20), nullable=False)
    result: Mapped[str] = mapped_column(String(20), nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(50), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(500), nullable=True)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (
        Index("ix_verification_logs_diploma_number", "diploma_number"),
        Index("ix_verification_logs_result", "result"),
        Index("ix_verification_logs_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return (
            f"<VerificationLog(id={self.id}, diploma_number={self.diploma_number}, "
            f"result={self.result})>"
        )
