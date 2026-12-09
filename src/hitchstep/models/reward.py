from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import CheckConstraint, UniqueConstraint

from ..extensions import db


class PersonalReward(db.Model):
    __tablename__ = "personal_rewards"
    __table_args__ = (
        CheckConstraint(
            "length(trim(description)) > 0",
            name="ck_personal_rewards_description",
        ),
        CheckConstraint(
            "start_date <= end_date",
            name="ck_personal_rewards_date_order",
        ),
        CheckConstraint(
            "success_mode IN ('all', 'minimum')",
            name="ck_personal_rewards_success_mode",
        ),
        CheckConstraint(
            "required_target_count > 0",
            name="ck_personal_rewards_required_target_count",
        ),
        CheckConstraint(
            "outcome IS NULL OR outcome IN "
            "('awaiting_decision', 'earned', 'consolation', 'not_obtained')",
            name="ck_personal_rewards_outcome",
        ),
        CheckConstraint(
            "(outcome IS NULL AND resolved_at IS NULL AND finalized_at IS NULL) OR "
            "(outcome = 'awaiting_decision' AND resolved_at IS NOT NULL "
            "AND finalized_at IS NULL) OR "
            "(outcome IN ('earned', 'consolation', 'not_obtained') "
            "AND resolved_at IS NOT NULL AND finalized_at IS NOT NULL)",
            name="ck_personal_rewards_outcome_timestamps",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    description = db.Column(db.String(120), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    success_mode = db.Column(db.String(10), nullable=False)
    required_target_count = db.Column(db.Integer, nullable=False)
    outcome = db.Column(db.String(20), nullable=True)
    resolved_at = db.Column(db.DateTime(timezone=True), nullable=True)
    finalized_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )

    user = db.relationship("User", back_populates="personal_rewards")
    targets = db.relationship(
        "PersonalRewardTarget",
        back_populates="reward",
        cascade="all, delete-orphan",
        order_by="PersonalRewardTarget.id",
    )


class PersonalRewardTarget(db.Model):
    __tablename__ = "personal_reward_targets"
    __table_args__ = (
        UniqueConstraint(
            "reward_id",
            "habit_id",
            name="uq_personal_reward_targets_reward_habit",
        ),
        CheckConstraint(
            "required_days > 0",
            name="ck_personal_reward_targets_required_days",
        ),
        CheckConstraint(
            "completed_days_at_resolution IS NULL OR "
            "completed_days_at_resolution >= 0",
            name="ck_personal_reward_targets_completed_days",
        ),
        CheckConstraint(
            "habit_id IS NOT NULL OR completed_days_at_resolution IS NOT NULL",
            name="ck_personal_reward_targets_detached_snapshot",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    reward_id = db.Column(
        db.Integer,
        db.ForeignKey("personal_rewards.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    habit_id = db.Column(
        db.Integer,
        db.ForeignKey("habits.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    habit_name_snapshot = db.Column(db.String(100), nullable=False)
    required_days = db.Column(db.Integer, nullable=False)
    completed_days_at_resolution = db.Column(db.Integer, nullable=True)

    reward = db.relationship("PersonalReward", back_populates="targets")
    habit = db.relationship("Habit", back_populates="reward_targets")
