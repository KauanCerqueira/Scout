"""Align legacy create-all databases with the migration schema.

Revision ID: 0006_align_legacy_schema
Revises: 0005_submission_state_machine
Create Date: 2026-07-22
"""

from alembic import op
import sqlalchemy as sa


revision = "0006_align_legacy_schema"
down_revision = "0005_submission_state_machine"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("UPDATE profile_versions SET target_roles = '[]' WHERE target_roles IS NULL")
    op.execute("UPDATE profile_versions SET locations = '[]' WHERE locations IS NULL")
    op.execute("UPDATE profile_versions SET work_models = '[]' WHERE work_models IS NULL")
    op.execute("UPDATE profile_versions SET known_gaps = '[]' WHERE known_gaps IS NULL")
    op.execute("UPDATE profile_versions SET attributes = '{}' WHERE attributes IS NULL")
    op.execute("UPDATE audit_logs SET payload = '{}' WHERE payload IS NULL")
    op.execute("UPDATE manual_review_items SET details = '{}' WHERE details IS NULL")

    with op.batch_alter_table("profiles") as batch:
        batch.alter_column("status", existing_type=sa.String(length=6), type_=sa.String(length=20), existing_nullable=False)
    with op.batch_alter_table("profile_settings") as batch:
        batch.alter_column("application_mode", existing_type=sa.String(length=9), type_=sa.String(length=20), existing_nullable=False)
    with op.batch_alter_table("profile_versions") as batch:
        for column in ("target_roles", "locations", "work_models", "known_gaps", "attributes"):
            batch.alter_column(column, existing_type=sa.JSON(), nullable=False)
    with op.batch_alter_table("audit_logs") as batch:
        batch.alter_column("payload", existing_type=sa.JSON(), nullable=False)
    with op.batch_alter_table("manual_review_items") as batch:
        batch.alter_column("reason", existing_type=sa.String(length=22), type_=sa.String(length=50), existing_nullable=False)
        batch.alter_column("status", existing_type=sa.String(length=8), type_=sa.String(length=20), existing_nullable=False)
        batch.alter_column("details", existing_type=sa.JSON(), nullable=False)


def downgrade() -> None:
    with op.batch_alter_table("manual_review_items") as batch:
        batch.alter_column("details", existing_type=sa.JSON(), nullable=True)
        batch.alter_column("status", existing_type=sa.String(length=20), type_=sa.String(length=8), existing_nullable=False)
        batch.alter_column("reason", existing_type=sa.String(length=50), type_=sa.String(length=22), existing_nullable=False)
    with op.batch_alter_table("audit_logs") as batch:
        batch.alter_column("payload", existing_type=sa.JSON(), nullable=True)
    with op.batch_alter_table("profile_versions") as batch:
        for column in ("target_roles", "locations", "work_models", "known_gaps", "attributes"):
            batch.alter_column(column, existing_type=sa.JSON(), nullable=True)
    with op.batch_alter_table("profile_settings") as batch:
        batch.alter_column("application_mode", existing_type=sa.String(length=20), type_=sa.String(length=9), existing_nullable=False)
    with op.batch_alter_table("profiles") as batch:
        batch.alter_column("status", existing_type=sa.String(length=20), type_=sa.String(length=6), existing_nullable=False)
