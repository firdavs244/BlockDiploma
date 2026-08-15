"""initial schema - create all tables

Revision ID: 001_initial
Revises:
Create Date: 2025-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')

    op.create_table(
        "universities",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("name", sa.String(500), nullable=False),
        sa.Column("code", sa.String(20), nullable=False),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("phone", sa.String(50), nullable=True),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("website", sa.String(500), nullable=True),
        sa.Column("logo_url", sa.String(1000), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("wallet_address", sa.String(50), nullable=True, unique=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index("ix_universities_code", "universities", ["code"])
    op.create_index("ix_universities_name", "universities", ["name"])
    op.create_index("ix_universities_is_active", "universities", ["is_active"])

    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(500), nullable=False),
        sa.Column("role", sa.String(30), nullable=False),
        sa.Column("university_id", sa.Uuid(), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
        sa.ForeignKeyConstraint(["university_id"], ["universities.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_users_email", "users", ["email"])
    op.create_index("ix_users_role", "users", ["role"])
    op.create_index("ix_users_university_id", "users", ["university_id"])
    op.create_index("ix_users_is_active", "users", ["is_active"])

    op.create_table(
        "diplomas",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("diploma_number", sa.String(20), nullable=False),
        sa.Column("diploma_serial", sa.String(10), nullable=True),
        sa.Column("student_full_name", sa.String(500), nullable=False),
        sa.Column("student_full_name_en", sa.String(500), nullable=True),
        sa.Column("student_pin", sa.String(14), nullable=True),
        sa.Column("specialization_name", sa.String(500), nullable=True),
        sa.Column("degree", sa.String(20), nullable=False),
        sa.Column("education_form", sa.String(20), nullable=False),
        sa.Column("speciality", sa.String(500), nullable=True),
        sa.Column("faculty", sa.String(500), nullable=True),
        sa.Column("graduation_year", sa.Integer(), nullable=False),
        sa.Column("gpa", sa.String(10), nullable=True),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("university_id", sa.Uuid(), nullable=False),
        sa.Column("registered_by_id", sa.Uuid(), nullable=False),
        sa.Column("blockchain_tx_hash", sa.String(100), nullable=True),
        sa.Column("blockchain_diploma_hash", sa.String(100), nullable=True),
        sa.Column("ipfs_hash", sa.String(200), nullable=True),
        sa.Column("revocation_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["university_id"], ["universities.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["registered_by_id"], ["users.id"], ondelete="RESTRICT"),
    )
    op.create_index("ix_diplomas_number_university", "diplomas", ["diploma_number", "university_id"], unique=True)
    op.create_index("ix_diplomas_student_full_name", "diplomas", ["student_full_name"])
    op.create_index("ix_diplomas_student_pin", "diplomas", ["student_pin"])
    op.create_index("ix_diplomas_status", "diplomas", ["status"])
    op.create_index("ix_diplomas_university_id", "diplomas", ["university_id"])
    op.create_index("ix_diplomas_graduation_year", "diplomas", ["graduation_year"])
    op.create_index("ix_diplomas_blockchain_tx_hash", "diplomas", ["blockchain_tx_hash"])

    op.create_table(
        "diploma_versions",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("diploma_id", sa.Uuid(), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("data_snapshot", sa.Text(), nullable=False),
        sa.Column("change_reason", sa.String(500), nullable=True),
        sa.Column("changed_by_id", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["diploma_id"], ["diplomas.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["changed_by_id"], ["users.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_diploma_versions_diploma_id", "diploma_versions", ["diploma_id"])
    op.create_index("ix_diploma_versions_diploma_version", "diploma_versions", ["diploma_id", "version_number"], unique=True)

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=True),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("entity_type", sa.String(50), nullable=False),
        sa.Column("entity_id", sa.String(50), nullable=True),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("ip_address", sa.String(50), nullable=True),
        sa.Column("user_agent", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_audit_logs_user_id", "audit_logs", ["user_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])
    op.create_index("ix_audit_logs_entity_type", "audit_logs", ["entity_type"])
    op.create_index("ix_audit_logs_entity_id", "audit_logs", ["entity_id"])
    op.create_index("ix_audit_logs_created_at", "audit_logs", ["created_at"])

    op.create_table(
        "verification_logs",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("diploma_number", sa.String(20), nullable=False),
        sa.Column("verification_method", sa.String(20), nullable=False),
        sa.Column("result", sa.String(20), nullable=False),
        sa.Column("ip_address", sa.String(50), nullable=True),
        sa.Column("user_agent", sa.String(500), nullable=True),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_verification_logs_diploma_number", "verification_logs", ["diploma_number"])
    op.create_index("ix_verification_logs_result", "verification_logs", ["result"])
    op.create_index("ix_verification_logs_created_at", "verification_logs", ["created_at"])


def downgrade() -> None:
    op.drop_table("verification_logs")
    op.drop_table("audit_logs")
    op.drop_table("diploma_versions")
    op.drop_table("diplomas")
    op.drop_table("users")
    op.drop_table("universities")
