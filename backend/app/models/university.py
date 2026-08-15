import uuid

from sqlalchemy import Boolean, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class University(TimestampMixin, Base):
    """University registered in the BlockDiploma system."""

    __tablename__ = "universities"

    name: Mapped[str] = mapped_column(String(500), nullable=False)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    logo_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    wallet_address: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True)

    users: Mapped[list["User"]] = relationship(  # noqa: F821
        back_populates="university",
        lazy="selectin",
    )
    diplomas: Mapped[list["Diploma"]] = relationship(  # noqa: F821
        back_populates="university",
        lazy="selectin",
    )

    __table_args__ = (
        Index("ix_universities_code", "code"),
        Index("ix_universities_name", "name"),
        Index("ix_universities_is_active", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<University(id={self.id}, code={self.code}, name={self.name})>"
