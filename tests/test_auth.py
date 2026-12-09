from __future__ import annotations

from datetime import timedelta

import pytest
from sqlalchemy import select
from werkzeug.security import check_password_hash

from getbetter import create_app
from getbetter.extensions import db
from getbetter.models import User


def test_create_user_command_hashes_password_and_prevents_casefold_duplicates(app):
    password = "long password to protect this account"
    result = app.test_cli_runner().invoke(
        args=["create-user"], input=f"Alice\n{password}\n{password}\n"
    )

    assert result.exit_code == 0
    assert "created" in result.output
    assert password not in result.output

    with app.app_context():
        user = db.session.scalar(
            select(User).where(User.normalized_username == "alice")
        )
        assert user is not None
        assert user.password_hash != password
        assert check_password_hash(user.password_hash, password)

    replacement = "another long password for this account"
    duplicate = app.test_cli_runner().invoke(
        args=["create-user"], input=f"ALICE\n{replacement}\n{replacement}\n"
    )
    assert duplicate.exit_code != 0
    assert "already provisioned" in duplicate.output
    assert replacement not in duplicate.output
    with app.app_context():
        user = db.session.scalar(
            select(User).where(User.normalized_username == "alice")
        )
        assert user is not None
        assert check_password_hash(user.password_hash, password)


def test_create_user_rejects_short_password(app):
    result = app.test_cli_runner().invoke(
        args=["create-user"], input="Alice\nshort\nshort\n"
    )
    assert result.exit_code != 0
    assert "at least 12 characters" in result.output
    with app.app_context():
        assert db.session.scalar(select(User)) is None


def test_login_is_case_insensitive_and_logout_clears_session(client, add_user):
    add_user(username="Alice")
    response = client.post(
        "/login", data={"username": " ALICE ", "password": "correct horse battery"}
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert client.get("/").status_code == 200

    response = client.post("/logout")
    assert response.status_code == 302
    assert client.get("/").status_code == 302
    assert "/login" in client.get("/").headers["Location"]


def test_invalid_credentials_have_the_same_message(client, add_user):
    add_user()
    wrong_password = client.post(
        "/login", data={"username": "TestUser", "password": "not the password"}
    )
    unknown_user = client.post(
        "/login", data={"username": "Nobody", "password": "not the password"}
    )

    assert wrong_password.status_code == unknown_user.status_code == 200
    assert b"Username or password is incorrect." in wrong_password.data
    assert b"Username or password is incorrect." in unknown_user.data
    assert client.get("/").status_code == 302


def test_external_next_destination_is_not_used(client, add_user):
    add_user()
    response = client.post(
        "/login?next=https://example.com/",
        data={"username": "TestUser", "password": "correct horse battery"},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_login_rejects_missing_csrf_token(app, client):
    app.config["WTF_CSRF_ENABLED"] = True
    response = client.post(
        "/login", data={"username": "TestUser", "password": "correct horse battery"}
    )
    assert response.status_code == 400
    assert client.get("/").status_code == 302


def test_production_requires_secret_and_uses_secure_cookie(tmp_path):
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app(
            {
                "APP_ENV": "production",
                "SECRET_KEY": None,
                "DATABASE_PATH": str(tmp_path / "secure.sqlite3"),
            }
        )

    app = create_app(
        {
            "APP_ENV": "production",
            "SECRET_KEY": "not-a-real-secret",
            "DATABASE_PATH": str(tmp_path / "secure.sqlite3"),
            "TESTING": True,
        }
    )
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert app.config["SESSION_COOKIE_SECURE"] is True
    assert app.permanent_session_lifetime <= timedelta(days=7)


def test_sqlite_foreign_keys_are_enabled(app):
    with app.app_context():
        enabled = db.session.execute(db.text("PRAGMA foreign_keys")).scalar_one()
    assert enabled == 1


def test_login_page_has_associated_labels(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert b'for="username"' in response.data
    assert b'for="password"' in response.data


def test_authenticated_navigation_marks_the_current_section(client, add_user):
    add_user()
    client.post(
        "/login",
        data={"username": "TestUser", "password": "correct horse battery"},
    )

    for path, current_href in (
        ("/", "/"),
        ("/habits/new", "/habits/manage"),
        ("/progress", "/progress"),
        ("/rewards/new", "/rewards"),
    ):
        response = client.get(path)
        assert response.status_code == 200
        page = response.get_data(as_text=True)
        navigation = page.split('<nav aria-label="Main navigation">', 1)[1].split(
            "</nav>", 1
        )[0]
        assert f'<a href="{current_href}" aria-current="page">' in navigation
        assert navigation.count('aria-current="page"') == 1


def test_safe_next_url_allows_local_path_only(app):
    from getbetter.auth.routes import _safe_next_url

    with app.app_context():
        assert _safe_next_url("/progress") == "/progress"
        assert _safe_next_url("https://example.com/progress") is None
        assert _safe_next_url("//example.com/progress") is None
        assert _safe_next_url("/%5C%5Cexample.com") is None


def test_invalid_application_timezone_fails_clearly(tmp_path):
    with pytest.raises(RuntimeError, match="APP_TIMEZONE"):
        create_app(
            {
                "APP_ENV": "test",
                "APP_TIMEZONE": "not/a-timezone",
                "DATABASE_PATH": str(tmp_path / "timezone.sqlite3"),
                "SECRET_KEY": "test-key",
            }
        )
