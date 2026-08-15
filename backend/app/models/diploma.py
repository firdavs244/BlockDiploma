import uuid
from enum import StrEnum

from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class DiplomaStatus(StrEnum):
    """Diploma lifecycle status."""

    PENDING = "PENDING"
    ACTIVE = "ACTIVE"
    REVOKED = "REVOKED"
    ARCHIVED = "ARCHIVED"


class Degree(StrEnum):
    """Academic degree type."""

    BACHELOR = "BACHELOR"
    MASTER = "MASTER"
    PHD = "PHD"
    DSC = "DSC"


class EducationForm(StrEnum):
    """Education form type."""

    KUNDUZGI = "KUNDUZGI"
    SIRTQI = "SIRTQI"
    KECHKI = "KECHKI"


class Diploma(TimestampMixin, Base):
    """Diploma record with blockchain verification data."""

    __tablename__ = "diplomas"

    diploma_number: Mapped[str] = mapped_column(String(20), nullable=False)
    diploma_serial: Mapped[str | None] = mapped_column(String(10), nullable=True)
    student_full_name: Mapped[str] = mapped_column(String(500), nullable=False)
    student_full_name_en: Mapped[str | None] = mapped_column(String(500), nullable=True)
    student_pin: Mapped[str | None] = mapped_column(String(14), nullable=True)
    degree: Mapped[str] = mapped_column(String(20), nullable=False, default=Degree.BACHELOR)
    education_form: Mapped[str] = mapped_column(
        String(20), nullable=False, default=EducationForm.KUNDUZGI
    )
    specialization_name: Mapped[str | None] = mapped_column(String(500), nullable=True)
    speciality: Mapped[str | None] = mapped_column(String(500), nullable=True)
    faculty: Mapped[str | None] = mapped_column(String(500), nullable=True)
    graduation_year: Mapped[int] = mapped_column(nullable=False)
    gpa: Mapped[str | None] = mapped_column(String(10), nullable=True)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=DiplomaStatus.PENDING,
    )
    university_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("universities.id", ondelete="RESTRICT"),
        nullable=False,
    )
    registered_by_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    blockchain_tx_hash: Mapped[str | None] = mapped_column(String(100), nullable=True)
    blockchain_diploma_hash: Mapped[str | None] = mapped_column(String(100), nullable=True)
    ipfs_hash: Mapped[str | None] = mapped_column(String(200), nullable=True)

    revocation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    university: Mapped["University"] = relationship(  # noqa: F821
        back_populates="diplomas",
        lazy="selectin",
    )
    registered_by: Mapped["User"] = relationship(lazy="selectin")  # noqa: F821
    versions: Mapped[list["DiplomaVersion"]] = relationship(  # noqa: F821
        back_populates="diploma",
        lazy="selectin",
    )

    __table_args__ = (
        Index(
            "ix_diplomas_number_university",
            "diploma_number",
            "university_id",
            unique=True,
        ),
        Index("ix_diplomas_student_full_name", "student_full_name"),
        Index("ix_diplomas_student_pin", "student_pin"),
        Index("ix_diplomas_status", "status"),
        Index("ix_diplomas_university_id", "university_id"),
        Index("ix_diplomas_graduation_year", "graduation_year"),
        Index("ix_diplomas_blockchain_tx_hash", "blockchain_tx_hash"),
    )

    def __repr__(self) -> str:
        return (
            f"<Diploma(id={self.id}, number={self.diploma_number}, "
            f"student={self.student_full_name}, status={self.status})>"
        )
