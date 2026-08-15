import uuid

from sqlalchemy import ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class DiplomaVersion(TimestampMixin, Base):
    """Versioned snapshot of diploma data for audit trail."""

    __tablename__ = "diploma_versions"

    diploma_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("diplomas.id", ondelete="CASCADE"),
        nullable=False,
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    data_snapshot: Mapped[str] = mapped_column(Text, nullable=False)
    change_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    changed_by_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    diploma: Mapped["Diploma"] = relationship(  # noqa: F821
        back_populates="versions",
        lazy="selectin",
    )
    changed_by: Mapped["User | None"] = relationship(lazy="selectin")  # noqa: F821

    __table_args__ = (
        Index("ix_diploma_versions_diploma_id", "diploma_id"),
        Index(
            "ix_diploma_versions_diploma_version",
            "diploma_id",
            "version_number",
            unique=True,
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<DiplomaVersion(id={self.id}, diploma_id={self.diploma_id}, "
            f"version={self.version_number})>"
        )
