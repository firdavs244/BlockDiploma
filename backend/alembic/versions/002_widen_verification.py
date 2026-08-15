"""widen verification_logs diploma_number column

Revision ID: 002_widen_verification
Revises: 001_initial
Create Date: 2025-03-21 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "002_widen_verification"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "verification_logs",
        "diploma_number",
        type_=sa.String(100),
        existing_type=sa.String(20),
        existing_nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        "verification_logs",
        "diploma_number",
        type_=sa.String(20),
        existing_type=sa.String(100),
        existing_nullable=False,
    )
