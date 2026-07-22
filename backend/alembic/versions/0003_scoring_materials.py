"""Persist scoring snapshots and generated materials.

Revision ID: 0003_scoring_materials
Revises: 0002_onboarding_sessions
Create Date: 2026-07-22
"""

from alembic import op
import sqlalchemy as sa

revision = "0003_scoring_materials"
down_revision = "0002_onboarding_sessions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("jobs") as batch:
        batch.add_column(sa.Column("content_hash", sa.String(length=64), nullable=True))
    with op.batch_alter_table("evaluations") as batch:
        batch.add_column(sa.Column("breakdown", sa.JSON(), nullable=False, server_default="{}"))
        batch.add_column(sa.Column("scorer_version", sa.String(length=20), nullable=False, server_default="1"))
        batch.add_column(sa.Column("job_content_hash", sa.String(length=64), nullable=True))
    op.create_table(
        "generated_resumes",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("evaluation_id", sa.String(), sa.ForeignKey("evaluations.id"), nullable=False),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("profile_version_id", sa.String(), sa.ForeignKey("profile_versions.id"), nullable=False),
        sa.Column("job_id", sa.String(), sa.ForeignKey("jobs.id"), nullable=False),
        sa.Column("storage_key", sa.String(length=100), nullable=False, unique=True),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("byte_size", sa.Integer(), nullable=False),
        sa.Column("generator_version", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    for column in ("evaluation_id", "profile_id", "profile_version_id", "job_id"):
        op.create_index(f"ix_generated_resumes_{column}", "generated_resumes", [column])
    op.create_table(
        "screening_answer_drafts",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("evaluation_id", sa.String(), sa.ForeignKey("evaluations.id"), nullable=False),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("profile_version_id", sa.String(), sa.ForeignKey("profile_versions.id"), nullable=False),
        sa.Column("job_id", sa.String(), sa.ForeignKey("jobs.id"), nullable=False),
        sa.Column("question", sa.String(length=500), nullable=False),
        sa.Column("answer", sa.String(length=2000), nullable=False),
        sa.Column("answer_hash", sa.String(length=64), nullable=False),
        sa.Column("generator_version", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    for column in ("evaluation_id", "profile_id", "profile_version_id", "job_id"):
        op.create_index(f"ix_screening_answer_drafts_{column}", "screening_answer_drafts", [column])
    with op.batch_alter_table("applications") as batch:
        batch.add_column(sa.Column("resume_id", sa.String(), nullable=True))
        batch.create_foreign_key("fk_applications_resume_id", "generated_resumes", ["resume_id"], ["id"])
        batch.create_index("ix_applications_resume_id", ["resume_id"])


def downgrade() -> None:
    with op.batch_alter_table("applications") as batch:
        batch.drop_index("ix_applications_resume_id")
        batch.drop_constraint("fk_applications_resume_id", type_="foreignkey")
        batch.drop_column("resume_id")
    for column in ("job_id", "profile_version_id", "profile_id", "evaluation_id"):
        op.drop_index(f"ix_screening_answer_drafts_{column}", table_name="screening_answer_drafts")
    op.drop_table("screening_answer_drafts")
    for column in ("job_id", "profile_version_id", "profile_id", "evaluation_id"):
        op.drop_index(f"ix_generated_resumes_{column}", table_name="generated_resumes")
    op.drop_table("generated_resumes")
    with op.batch_alter_table("evaluations") as batch:
        batch.drop_column("job_content_hash")
        batch.drop_column("scorer_version")
        batch.drop_column("breakdown")
    with op.batch_alter_table("jobs") as batch:
        batch.drop_column("content_hash")
