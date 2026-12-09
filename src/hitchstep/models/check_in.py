from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import UniqueConstraint

from ..extensions import db


class CheckIn(db.Model):
    __tablename__ = "check_ins"
    __table_args__ = (
        UniqueConstraint("habit_id", "date", name="uq_check_ins_habit_date"),
    )

    id = db.Column(db.Integer, primary_key=True)
    habit_id = db.Column(
        db.Integer,
        db.ForeignKey("habits.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    date = db.Column(db.Date, nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )

    habit = db.relationship("Habit", back_populates="check_ins")
