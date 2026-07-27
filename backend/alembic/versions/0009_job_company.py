"""Add the company name to discovered jobs.

Revision ID: 0009_job_company
Revises: 0008_discovery_runs
Create Date: 2026-07-27
"""

from alembic import op
import sqlalchemy as sa


revision = "0009_job_company"
down_revision = "0008_discovery_runs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("jobs", sa.Column("company", sa.String(length=200), nullable=True))


def downgrade() -> None:
    op.drop_column("jobs", "company")
