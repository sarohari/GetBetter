from __future__ import annotations

from datetime import UTC, datetime

from flask_login import UserMixin

from ..extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), nullable=False)
    normalized_username = db.Column(db.String(256), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )

    habits = db.relationship(
        "Habit",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    personal_rewards = db.relationship(
        "PersonalReward",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
