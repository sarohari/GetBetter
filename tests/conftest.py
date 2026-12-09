from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pytest
from werkzeug.security import generate_password_hash

from hitchstep import create_app
from hitchstep.extensions import db
from hitchstep.models import CheckIn, Habit, User


@pytest.fixture
def app(tmp_path):
    application = create_app(
        {
            "APP_ENV": "test",
            "APP_TIMEZONE": "UTC",
            "DATABASE_PATH": str(tmp_path / "test.sqlite3"),
            "SECRET_KEY": "test-only-signing-key",
            "TESTING": True,
            "WTF_CSRF_ENABLED": False,
        }
    )
    with application.app_context():
        db.create_all()
    yield application
    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def add_user(app):
    def factory(
        username: str = "TestUser", password: str = "correct horse battery"
    ) -> User:
        normalized = username.strip().casefold()
        user = User(
            username=username.strip(),
            normalized_username=normalized,
            password_hash=generate_password_hash(password),
        )
        with app.app_context():
            db.session.add(user)
            db.session.commit()
            return SimpleNamespace(id=user.id, username=user.username)

    return factory


@pytest.fixture
def add_habit(app):
    def factory(
        user_id: int,
        name: str = "Read",
        schedule_type: str = "daily",
        weekly_target: int | None = None,
        status: str = "active",
        category: str = "Hobbies",
    ) -> Habit:
        with app.app_context():
            habit = Habit(
                user_id=user_id,
                name=name,
                category=category,
                schedule_type=schedule_type,
                weekly_target=weekly_target,
                status=status,
            )
            db.session.add(habit)
            db.session.commit()
            return SimpleNamespace(id=habit.id)

    return factory


@pytest.fixture
def add_check_in(app):
    def factory(habit_id: int, check_date: date) -> CheckIn:
        with app.app_context():
            check_in = CheckIn(habit_id=habit_id, date=check_date)
            db.session.add(check_in)
            db.session.commit()
            return SimpleNamespace(id=check_in.id)

    return factory
