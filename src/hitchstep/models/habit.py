from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import CheckConstraint

from ..extensions import db


class Habit(db.Model):
    __tablename__ = "habits"
    __table_args__ = (
        CheckConstraint(
            "category IN ('Health', 'Fitness', 'Hobbies', 'Social')",
            name="ck_habits_category",
        ),
        CheckConstraint(
            "schedule_type IN ('daily', 'weekly')", name="ck_habits_schedule_type"
        ),
        CheckConstraint(
            "(schedule_type = 'daily' AND weekly_target IS NULL) OR "
            "(schedule_type = 'weekly' AND weekly_target BETWEEN 1 AND 7)",
            name="ck_habits_schedule_target",
        ),
        CheckConstraint(
            "status IN ('active', 'paused', 'archived')", name="ck_habits_status"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(20), nullable=False)
    description = db.Column(db.String(50), nullable=True)
    schedule_type = db.Column(db.String(10), nullable=False)
    weekly_target = db.Column(db.Integer, nullable=True)
    status = db.Column(db.String(10), nullable=False, default="active")
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )

    user = db.relationship("User", back_populates="habits")
    check_ins = db.relationship(
        "CheckIn",
        back_populates="habit",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="CheckIn.date",
    )
    reward_targets = db.relationship(
        "PersonalRewardTarget",
        back_populates="habit",
        passive_deletes="all",
    )
