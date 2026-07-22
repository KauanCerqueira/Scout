"""Guarantee unique evaluation snapshots.

Revision ID: 0007_unique_evaluation_snapshots
Revises: 0006_align_legacy_schema
Create Date: 2026-07-22
"""

from alembic import op
import sqlalchemy as sa


revision = "0007_unique_evaluation_snapshots"
down_revision = "0006_align_legacy_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "evaluation_aliases",
        sa.Column("alias_id", sa.String(), primary_key=True),
        sa.Column("evaluation_id", sa.String(), sa.ForeignKey("evaluations.id"), nullable=False),
    )
    op.create_index("ix_evaluation_aliases_evaluation_id", "evaluation_aliases", ["evaluation_id"])
    op.execute(
        """
        CREATE TEMPORARY TABLE evaluation_dedup_map AS
        SELECT id AS duplicate_id, keeper_id
        FROM (
            SELECT id,
                   FIRST_VALUE(id) OVER (
                       PARTITION BY profile_id, profile_version_id, job_id,
                                    scorer_version, job_content_hash
                       ORDER BY created_at, id
                   ) AS keeper_id,
                   ROW_NUMBER() OVER (
                       PARTITION BY profile_id, profile_version_id, job_id,
                                    scorer_version, job_content_hash
                       ORDER BY created_at, id
                   ) AS row_number
            FROM evaluations
            WHERE job_content_hash IS NOT NULL
        )
        WHERE row_number > 1
        """
    )
    op.execute(
        """
        INSERT INTO evaluation_aliases (alias_id, evaluation_id)
        SELECT duplicate_id, keeper_id FROM evaluation_dedup_map
        """
    )
    for table in ("generated_resumes", "screening_answer_drafts", "applications"):
        op.execute(
            f"""
            UPDATE {table}
            SET evaluation_id = (
                SELECT keeper_id FROM evaluation_dedup_map
                WHERE duplicate_id = {table}.evaluation_id
            )
            WHERE evaluation_id IN (SELECT duplicate_id FROM evaluation_dedup_map)
            """
        )
    op.execute("DELETE FROM evaluations WHERE id IN (SELECT duplicate_id FROM evaluation_dedup_map)")
    op.execute(
        """
        UPDATE manual_review_items
        SET details = json_set(
            details,
            '$.evaluation_id',
            (SELECT evaluation_id FROM evaluation_aliases
             WHERE alias_id = json_extract(manual_review_items.details, '$.evaluation_id'))
        )
        WHERE json_extract(details, '$.evaluation_id') IN (SELECT alias_id FROM evaluation_aliases)
        """
    )
    op.execute("DROP TABLE evaluation_dedup_map")
    with op.batch_alter_table("evaluations") as batch:
        batch.create_unique_constraint(
            "uq_evaluations_snapshot",
            ["profile_id", "profile_version_id", "job_id", "scorer_version", "job_content_hash"],
        )


def downgrade() -> None:
    with op.batch_alter_table("evaluations") as batch:
        batch.drop_constraint("uq_evaluations_snapshot", type_="unique")
    op.drop_index("ix_evaluation_aliases_evaluation_id", table_name="evaluation_aliases")
    op.drop_table("evaluation_aliases")
