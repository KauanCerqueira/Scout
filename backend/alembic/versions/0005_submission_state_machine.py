"""Add submission leases and attempt history.

Revision ID: 0005_submission_state_machine
Revises: 0004_discovery_health
Create Date: 2026-07-22
"""

from alembic import op
import sqlalchemy as sa

revision = "0005_submission_state_machine"
down_revision = "0004_discovery_health"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("applications") as batch:
        batch.add_column(sa.Column("evaluation_id", sa.String(), nullable=True))
        batch.add_column(sa.Column("platform", sa.String(length=40), nullable=True))
        batch.add_column(sa.Column("submission_date_local", sa.Date(), nullable=True))
        batch.add_column(sa.Column("reservation_at", sa.DateTime(timezone=True), nullable=True))
        batch.add_column(sa.Column("lease_token", sa.String(length=64), nullable=True))
        batch.add_column(sa.Column("lease_expires_at", sa.DateTime(timezone=True), nullable=True))
        batch.add_column(sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"))
        batch.add_column(sa.Column("external_reference", sa.String(length=200), nullable=True))
        batch.add_column(sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True))
        batch.add_column(sa.Column("last_error_code", sa.String(length=100), nullable=True))
        batch.add_column(sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.current_timestamp()))
        batch.create_foreign_key("fk_applications_evaluation_id", "evaluations", ["evaluation_id"], ["id"])
        batch.create_index("ix_applications_evaluation_id", ["evaluation_id"])
        batch.create_index("ix_applications_platform", ["platform"])
        batch.create_index("ix_applications_status", ["status"])
        batch.create_index("ix_applications_submission_date_local", ["submission_date_local"])
    op.execute(
        """
        INSERT INTO evaluations
            (id, profile_id, profile_version_id, job_id, score, decision, reason,
             created_at, breakdown, scorer_version, job_content_hash)
        SELECT lower(hex(randomblob(16))), a.profile_id, a.profile_version_id,
               a.job_id, NULL, 'revisao_manual', 'migracao_legada',
               a.created_at, '{}', '1', j.content_hash
        FROM applications AS a
        JOIN jobs AS j ON j.id = a.job_id
        WHERE NOT EXISTS (
            SELECT 1 FROM evaluations AS e
            WHERE e.profile_id = a.profile_id AND e.job_id = a.job_id
              AND e.profile_version_id = a.profile_version_id
        )
        """
    )
    op.execute(
        """
        UPDATE applications
        SET evaluation_id = (
                SELECT e.id FROM evaluations AS e
                WHERE e.profile_id = applications.profile_id
                  AND e.job_id = applications.job_id
                  AND e.profile_version_id = applications.profile_version_id
                ORDER BY e.created_at DESC LIMIT 1
            ),
            platform = (
                SELECT j.source FROM jobs AS j WHERE j.id = applications.job_id
            )
        WHERE evaluation_id IS NULL
        """
    )
    with op.batch_alter_table("applications") as batch:
        batch.alter_column("evaluation_id", nullable=False)
        batch.alter_column("platform", nullable=False)
    op.create_table(
        "submission_attempts",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("application_id", sa.String(), sa.ForeignKey("applications.id"), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("lease_token", sa.String(length=64), nullable=False),
        sa.Column("outcome", sa.String(length=40), nullable=False),
        sa.Column("external_reference", sa.String(length=200), nullable=True),
        sa.Column("error_code", sa.String(length=100), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("application_id", "number"),
    )
    op.create_index("ix_submission_attempts_application_id", "submission_attempts", ["application_id"])


def downgrade() -> None:
    op.drop_index("ix_submission_attempts_application_id", table_name="submission_attempts")
    op.drop_table("submission_attempts")
    with op.batch_alter_table("applications") as batch:
        for name in ("ix_applications_submission_date_local", "ix_applications_status", "ix_applications_platform", "ix_applications_evaluation_id"):
            batch.drop_index(name)
        batch.drop_constraint("fk_applications_evaluation_id", type_="foreignkey")
        for column in ("updated_at", "last_error_code", "submitted_at", "external_reference", "attempt_count", "lease_expires_at", "lease_token", "reservation_at", "submission_date_local", "platform", "evaluation_id"):
            batch.drop_column(column)
