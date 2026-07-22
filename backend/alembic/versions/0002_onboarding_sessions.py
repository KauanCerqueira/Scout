"""Add durable onboarding sessions and job comparison fields.

Revision ID: 0002_onboarding_sessions
Revises: 0001_initial_schema
Create Date: 2026-07-22
"""

from alembic import op
import sqlalchemy as sa


revision = "0002_onboarding_sessions"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("jobs") as batch:
        batch.add_column(sa.Column("location", sa.String(length=160), nullable=True))
        batch.add_column(sa.Column("work_model", sa.String(length=40), nullable=True))
        batch.add_column(sa.Column("description", sa.Text(), nullable=True))
        batch.add_column(sa.Column("salary_currency", sa.String(length=3), nullable=False, server_default="BRL"))
    op.create_table(
        "onboarding_sessions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("stage", sa.String(length=20), nullable=False),
        sa.Column("external_processing_notice_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("extracted_proposal", sa.JSON(), nullable=False),
        sa.Column("questions", sa.JSON(), nullable=False),
        sa.Column("answers", sa.JSON(), nullable=False),
        sa.Column("salary_research", sa.JSON(), nullable=False),
        sa.Column("last_error", sa.String(length=300), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_onboarding_sessions_profile_id", "onboarding_sessions", ["profile_id"])
    op.create_index("ix_onboarding_sessions_stage", "onboarding_sessions", ["stage"])
    op.create_table(
        "resume_uploads",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("session_id", sa.String(), sa.ForeignKey("onboarding_sessions.id"), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("media_type", sa.String(length=100), nullable=False),
        sa.Column("byte_size", sa.Integer(), nullable=False),
        sa.Column("extracted_characters", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_resume_uploads_session_id", "resume_uploads", ["session_id"])


def downgrade() -> None:
    op.drop_index("ix_resume_uploads_session_id", table_name="resume_uploads")
    op.drop_table("resume_uploads")
    op.drop_index("ix_onboarding_sessions_stage", table_name="onboarding_sessions")
    op.drop_index("ix_onboarding_sessions_profile_id", table_name="onboarding_sessions")
    op.drop_table("onboarding_sessions")
    with op.batch_alter_table("jobs") as batch:
        batch.drop_column("salary_currency")
        batch.drop_column("description")
        batch.drop_column("work_model")
        batch.drop_column("location")
