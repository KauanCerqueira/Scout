"""Introduce user-owned profiles, sessions, subscriptions and usage.

Revision ID: 0010_user_owned_saas
Revises: 0009_job_company
Create Date: 2026-07-27
"""

from datetime import UTC, datetime
from uuid import uuid4

from alembic import op
import sqlalchemy as sa


revision = "0010_user_owned_saas"
down_revision = "0009_job_company"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("password_hash", sa.String(length=512), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("email_verified_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_status", "users", ["status"])

    with op.batch_alter_table("profiles") as batch:
        batch.add_column(sa.Column("user_id", sa.String(), nullable=True))
        batch.create_foreign_key("fk_profiles_user_id", "users", ["user_id"], ["id"])
        batch.create_index("ix_profiles_user_id", ["user_id"])
        batch.create_unique_constraint("uq_profiles_user_id", ["user_id"])

    connection = op.get_bind()
    profiles = connection.execute(sa.text("SELECT id, created_at FROM profiles")).fetchall()
    now = datetime.now(UTC).replace(tzinfo=None)
    for profile_id, created_at in profiles:
        user_id = str(uuid4())
        short = str(profile_id).replace("-", "")[:12]
        connection.execute(
            sa.text(
                """INSERT INTO users
                   (id, name, email, password_hash, status, created_at, updated_at)
                   VALUES (:id, :name, :email, NULL, 'legacy_unclaimed', :created_at, :updated_at)"""
            ),
            {
                "id": user_id,
                "name": f"Perfil legado {short}",
                "email": f"legacy-{short}@local.invalid",
                "created_at": created_at or now,
                "updated_at": now,
            },
        )
        connection.execute(
            sa.text("UPDATE profiles SET user_id = :user_id WHERE id = :profile_id"),
            {"user_id": user_id, "profile_id": profile_id},
        )

    op.create_table(
        "user_sessions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("revoked_at", sa.DateTime(), nullable=True),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index("ix_user_sessions_user_id", "user_sessions", ["user_id"])
    op.create_index("ix_user_sessions_token_hash", "user_sessions", ["token_hash"], unique=True)
    op.create_index("ix_user_sessions_expires_at", "user_sessions", ["expires_at"])

    op.create_table(
        "subscriptions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("provider", sa.String(length=40), nullable=False),
        sa.Column("provider_customer_id", sa.String(length=200), nullable=True),
        sa.Column("provider_subscription_id", sa.String(length=200), nullable=True),
        sa.Column("plan_code", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("trial_opportunity_limit", sa.Integer(), nullable=False),
        sa.Column("current_period_end", sa.DateTime(), nullable=True),
        sa.Column("cancel_at_period_end", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index("ix_subscriptions_user_id", "subscriptions", ["user_id"], unique=True)
    op.create_index("ix_subscriptions_status", "subscriptions", ["status"])

    for profile_id, _ in profiles:
        user_id = connection.execute(
            sa.text("SELECT user_id FROM profiles WHERE id = :profile_id"),
            {"profile_id": profile_id},
        ).scalar_one()
        connection.execute(
            sa.text(
                """INSERT INTO subscriptions
                   (id, user_id, provider, plan_code, status, trial_opportunity_limit,
                    cancel_at_period_end, created_at, updated_at)
                   VALUES (:id, :user_id, 'local', 'scout_individual', 'trial', 3, 0, :now, :now)"""
            ),
            {"id": str(uuid4()), "user_id": user_id, "now": now},
        )

    op.create_table(
        "usage_events",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("profile_id", sa.String(), sa.ForeignKey("profiles.id"), nullable=True),
        sa.Column("metric", sa.String(length=80), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("idempotency_key", sa.String(length=200), nullable=False),
        sa.Column("cost_usd_micros", sa.Integer(), nullable=False),
        sa.Column("occurred_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("idempotency_key"),
    )
    op.create_index("ix_usage_events_user_id", "usage_events", ["user_id"])
    op.create_index("ix_usage_events_profile_id", "usage_events", ["profile_id"])
    op.create_index("ix_usage_events_metric", "usage_events", ["metric"])
    op.create_index("ix_usage_events_occurred_at", "usage_events", ["occurred_at"])


def downgrade() -> None:
    op.drop_table("usage_events")
    op.drop_table("subscriptions")
    op.drop_table("user_sessions")
    with op.batch_alter_table("profiles") as batch:
        batch.drop_constraint("uq_profiles_user_id", type_="unique")
        batch.drop_constraint("fk_profiles_user_id", type_="foreignkey")
        batch.drop_index("ix_profiles_user_id")
        batch.drop_column("user_id")
    op.drop_table("users")
