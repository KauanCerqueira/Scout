"""Initial Scout schema, frozen at revision creation time.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-07-22
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "profiles",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("current_version_id", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_profiles_status", "profiles", ["status"])
    op.create_index("ix_profiles_current_version_id", "profiles", ["current_version_id"])
    op.create_table(
        "profile_versions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("label", sa.String(length=120), nullable=False),
        sa.Column("profession", sa.String(length=120), nullable=False),
        sa.Column("target_roles", sa.JSON(), nullable=False),
        sa.Column("locations", sa.JSON(), nullable=False),
        sa.Column("work_models", sa.JSON(), nullable=False),
        sa.Column("known_gaps", sa.JSON(), nullable=False),
        sa.Column("salary_min_brl", sa.Integer(), nullable=True),
        sa.Column("salary_max_brl", sa.Integer(), nullable=True),
        sa.Column("attributes", sa.JSON(), nullable=False),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("profile_id", "number"),
    )
    op.create_index("ix_profile_versions_profile_id", "profile_versions", ["profile_id"])
    op.create_table(
        "profile_settings",
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), primary_key=True),
        sa.Column("application_mode", sa.String(length=20), nullable=False),
        sa.Column("score_threshold", sa.Integer(), nullable=False),
        sa.Column("daily_submission_limit", sa.Integer(), nullable=False),
        sa.Column("kill_switch_enabled", sa.Boolean(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "profile_platform_configs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("platform", sa.String(length=40), nullable=False),
        sa.Column("discovery_enabled", sa.Boolean(), nullable=False),
        sa.Column("submission_enabled", sa.Boolean(), nullable=False),
        sa.Column("account_configured", sa.Boolean(), nullable=False),
        sa.Column("automation_blocked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("automation_block_reason", sa.String(length=100), nullable=True),
        sa.UniqueConstraint("profile_id", "platform"),
    )
    op.create_index("ix_profile_platform_configs_profile_id", "profile_platform_configs", ["profile_id"])
    op.create_index("ix_profile_platform_configs_platform", "profile_platform_configs", ["platform"])
    op.create_table(
        "source_health",
        sa.Column("platform", sa.String(length=40), primary_key=True),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("disabled_reason", sa.String(length=200), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "authentication_challenges",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("platform", sa.String(length=40), nullable=False),
        sa.Column("local_date", sa.Date(), nullable=False),
        sa.Column("ordinal", sa.Integer(), nullable=False),
        sa.Column("challenge_type", sa.String(length=40), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("profile_id", "platform", "local_date", "ordinal"),
    )
    op.create_index("ix_authentication_challenges_profile_id", "authentication_challenges", ["profile_id"])
    op.create_index("ix_authentication_challenges_platform", "authentication_challenges", ["platform"])
    op.create_index("ix_authentication_challenges_local_date", "authentication_challenges", ["local_date"])
    op.create_table(
        "jobs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("source", sa.String(length=40), nullable=False),
        sa.Column("url", sa.String(length=2048), nullable=False),
        sa.Column("title", sa.String(length=300), nullable=False),
        sa.Column("salary_min_brl", sa.Integer(), nullable=True),
        sa.Column("salary_max_brl", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("source", "url"),
    )
    op.create_index("ix_jobs_source", "jobs", ["source"])
    op.create_table(
        "evaluations",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("profile_version_id", sa.String(), sa.ForeignKey("profile_versions.id"), nullable=False),
        sa.Column("job_id", sa.String(), sa.ForeignKey("jobs.id"), nullable=False),
        sa.Column("score", sa.Integer(), nullable=True),
        sa.Column("decision", sa.String(length=40), nullable=False),
        sa.Column("reason", sa.String(length=200), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    for column in ("profile_id", "profile_version_id", "job_id"):
        op.create_index(f"ix_evaluations_{column}", "evaluations", [column])
    op.create_table(
        "applications",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("profile_version_id", sa.String(), sa.ForeignKey("profile_versions.id"), nullable=False),
        sa.Column("job_id", sa.String(), sa.ForeignKey("jobs.id"), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("profile_id", "job_id"),
    )
    for column in ("profile_id", "profile_version_id", "job_id"):
        op.create_index(f"ix_applications_{column}", "applications", [column])
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("profile_version_id", sa.String(), sa.ForeignKey("profile_versions.id"), nullable=True),
        sa.Column("job_id", sa.String(), sa.ForeignKey("jobs.id"), nullable=True),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column("automatic_submission_succeeded", sa.Boolean(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
    )
    for column in ("profile_id", "job_id", "occurred_at"):
        op.create_index(f"ix_audit_logs_{column}", "audit_logs", [column])
    op.create_table(
        "manual_review_items",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("job_id", sa.String(), sa.ForeignKey("jobs.id"), nullable=True),
        sa.Column("reason", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("idempotency_key", sa.String(length=200), nullable=False),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("profile_id", "idempotency_key"),
    )
    op.create_index("ix_manual_review_items_profile_id", "manual_review_items", ["profile_id"])
    op.create_index("ix_manual_review_items_job_id", "manual_review_items", ["job_id"])


def downgrade() -> None:
    for table in ("manual_review_items", "audit_logs", "applications", "evaluations", "jobs", "authentication_challenges", "source_health", "profile_platform_configs", "profile_settings", "profile_versions", "profiles"):
        op.drop_table(table)
