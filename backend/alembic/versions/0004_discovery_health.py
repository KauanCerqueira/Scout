"""Track discovery source failures.

Revision ID: 0004_discovery_health
Revises: 0003_scoring_materials
Create Date: 2026-07-22
"""

from alembic import op
import sqlalchemy as sa

revision = "0004_discovery_health"
down_revision = "0003_scoring_materials"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("source_health") as batch:
        batch.add_column(sa.Column("consecutive_failures", sa.Integer(), nullable=False, server_default="0"))
        batch.add_column(sa.Column("last_success_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("source_health") as batch:
        batch.drop_column("last_success_at")
        batch.drop_column("consecutive_failures")
