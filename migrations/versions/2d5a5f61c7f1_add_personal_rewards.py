"""Add personal rewards.

Revision ID: 2d5a5f61c7f1
Revises: 6bc9a35484d7
Create Date: 2026-12-09
"""

import sqlalchemy as sa
from alembic import op

revision = "2d5a5f61c7f1"
down_revision = "6bc9a35484d7"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "personal_rewards",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("description", sa.String(length=120), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("success_mode", sa.String(length=10), nullable=False),
        sa.Column("required_target_count", sa.Integer(), nullable=False),
        sa.Column("outcome", sa.String(length=20), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finalized_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "length(trim(description)) > 0",
            name="ck_personal_rewards_description",
        ),
        sa.CheckConstraint(
            "start_date <= end_date",
            name="ck_personal_rewards_date_order",
        ),
        sa.CheckConstraint(
            "success_mode IN ('all', 'minimum')",
            name="ck_personal_rewards_success_mode",
        ),
        sa.CheckConstraint(
            "required_target_count > 0",
            name="ck_personal_rewards_required_target_count",
        ),
        sa.CheckConstraint(
            "outcome IS NULL OR outcome IN "
            "('awaiting_decision', 'earned', 'consolation', 'not_obtained')",
            name="ck_personal_rewards_outcome",
        ),
        sa.CheckConstraint(
            "(outcome IS NULL AND resolved_at IS NULL AND finalized_at IS NULL) OR "
            "(outcome = 'awaiting_decision' AND resolved_at IS NOT NULL "
            "AND finalized_at IS NULL) OR "
            "(outcome IN ('earned', 'consolation', 'not_obtained') "
            "AND resolved_at IS NOT NULL AND finalized_at IS NOT NULL)",
            name="ck_personal_rewards_outcome_timestamps",
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_personal_rewards_user_id",
        "personal_rewards",
        ["user_id"],
        unique=False,
    )

    op.create_table(
        "personal_reward_targets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("reward_id", sa.Integer(), nullable=False),
        sa.Column("habit_id", sa.Integer(), nullable=True),
        sa.Column("habit_name_snapshot", sa.String(length=100), nullable=False),
        sa.Column("required_days", sa.Integer(), nullable=False),
        sa.Column("completed_days_at_resolution", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "required_days > 0",
            name="ck_personal_reward_targets_required_days",
        ),
        sa.CheckConstraint(
            "completed_days_at_resolution IS NULL OR "
            "completed_days_at_resolution >= 0",
            name="ck_personal_reward_targets_completed_days",
        ),
        sa.CheckConstraint(
            "habit_id IS NOT NULL OR completed_days_at_resolution IS NOT NULL",
            name="ck_personal_reward_targets_detached_snapshot",
        ),
        sa.ForeignKeyConstraint(
            ["habit_id"],
            ["habits.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["reward_id"],
            ["personal_rewards.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "reward_id",
            "habit_id",
            name="uq_personal_reward_targets_reward_habit",
        ),
    )
    op.create_index(
        "ix_personal_reward_targets_habit_id",
        "personal_reward_targets",
        ["habit_id"],
        unique=False,
    )
    op.create_index(
        "ix_personal_reward_targets_reward_id",
        "personal_reward_targets",
        ["reward_id"],
        unique=False,
    )


def downgrade():
    op.drop_index(
        "ix_personal_reward_targets_reward_id",
        table_name="personal_reward_targets",
    )
    op.drop_index(
        "ix_personal_reward_targets_habit_id",
        table_name="personal_reward_targets",
    )
    op.drop_table("personal_reward_targets")
    op.drop_index("ix_personal_rewards_user_id", table_name="personal_rewards")
    op.drop_table("personal_rewards")
