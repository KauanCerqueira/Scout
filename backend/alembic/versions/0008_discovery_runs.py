"""Track user-triggered discovery runs.

Revision ID: 0008_discovery_runs
Revises: 0007_unique_evaluation_snapshots
Create Date: 2026-07-27
"""

from alembic import op
import sqlalchemy as sa


revision = "0008_discovery_runs"
down_revision = "0007_unique_evaluation_snapshots"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "discovery_runs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("platforms", sa.JSON(), nullable=False),
        sa.Column("completed_platforms", sa.JSON(), nullable=False),
        sa.Column("failed_platforms", sa.JSON(), nullable=False),
        sa.Column("evaluation_ids", sa.JSON(), nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=True),
        sa.Column("finished_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_discovery_runs_profile_id", "discovery_runs", ["profile_id"])
    op.create_index("ix_discovery_runs_status", "discovery_runs", ["status"])
    op.create_index("ix_discovery_runs_created_at", "discovery_runs", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_discovery_runs_created_at", table_name="discovery_runs")
    op.drop_index("ix_discovery_runs_status", table_name="discovery_runs")
    op.drop_index("ix_discovery_runs_profile_id", table_name="discovery_runs")
    op.drop_table("discovery_runs")
