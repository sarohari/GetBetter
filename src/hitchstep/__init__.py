from __future__ import annotations

import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from flask import Flask, render_template
from flask_wtf.csrf import CSRFError
from sqlalchemy.exc import SQLAlchemyError

from .auth import auth_bp
from .auth.cli import register_commands
from .config import database_path_for_environment
from .extensions import csrf, db, login_manager, migrate
from .habits import habits_bp
from .models import User
from .rewards import rewards_bp


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        APP_ENV=os.getenv("APP_ENV", "development").lower(),
        APP_TIMEZONE=os.getenv("APP_TIMEZONE", "UTC"),
        SECRET_KEY=os.getenv("SECRET_KEY"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=False,
        PERMANENT_SESSION_LIFETIME=timedelta(days=7),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.update(test_config)

    environment = app.config["APP_ENV"]
    if environment == "production" and not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY must be configured in production.")
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = "development-only-not-for-production"

    try:
        ZoneInfo(app.config["APP_TIMEZONE"])
    except (KeyError, ZoneInfoNotFoundError) as error:
        raise RuntimeError("APP_TIMEZONE must name a valid IANA timezone.") from error

    configured_path = app.config.get("DATABASE_PATH") or os.getenv("DATABASE_PATH")
    if configured_path is None:
        configured_path = database_path_for_environment(environment, app.instance_path)

    database_path = Path(configured_path).expanduser().resolve()
    if not database_path.parent.exists():
        if environment == "production":
            raise RuntimeError(
                f"Database directory does not exist: {database_path.parent}"
            )
        database_path.parent.mkdir(parents=True, exist_ok=True)

    app.config["DATABASE_PATH"] = str(database_path)
    app.config["SQLALCHEMY_DATABASE_URI"] = app.config.get(
        "SQLALCHEMY_DATABASE_URI", f"sqlite:///{database_path}"
    )

    if environment == "production":
        app.config["SESSION_COOKIE_SECURE"] = True
    lifetime = app.config["PERMANENT_SESSION_LIFETIME"]
    if isinstance(lifetime, (int, float)):
        lifetime = timedelta(seconds=lifetime)
    app.config["PERMANENT_SESSION_LIFETIME"] = min(lifetime, timedelta(days=7))

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please sign in to continue."
    login_manager.login_message_category = "info"

    @login_manager.user_loader
    def load_user(user_id: str) -> User | None:
        try:
            return db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

    app.register_blueprint(auth_bp)
    app.register_blueprint(habits_bp)
    app.register_blueprint(rewards_bp)
    register_commands(app)

    @app.get("/health")
    def health() -> tuple[dict[str, str], int]:
        return {"status": "ok"}, 200

    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(_error: SQLAlchemyError) -> tuple[str, int]:
        db.session.rollback()
        app.logger.error("Unhandled database error.")
        return render_template("errors/500.html"), 500

    @app.errorhandler(404)
    def not_found(_error: Exception) -> tuple[str, int]:
        return render_template("errors/404.html"), 404

    @app.errorhandler(CSRFError)
    def handle_csrf_error(_error: CSRFError) -> tuple[str, int]:
        return render_template("errors/400.html"), 400

    @app.errorhandler(500)
    def internal_error(_error: Exception) -> tuple[str, int]:
        return render_template("errors/500.html"), 500

    return app
