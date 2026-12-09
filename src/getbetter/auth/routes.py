from __future__ import annotations

from urllib.parse import unquote, urlsplit

from flask import (
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import current_user, login_user, logout_user
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..models import User
from . import auth_bp
from .forms import LoginForm
from .identity import normalize_username

_DUMMY_PASSWORD_HASH = generate_password_hash(
    "dummy-password-used-only-for-unknown-user-lookups"
)


def _safe_next_url(candidate: str | None) -> str | None:
    if not candidate:
        return None
    parsed = urlsplit(candidate)
    decoded_path = unquote(parsed.path)
    if (
        parsed.scheme
        or parsed.netloc
        or not decoded_path.startswith("/")
        or decoded_path.startswith("//")
        or "\\" in decoded_path
    ):
        return None
    return candidate


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("habits.today"))

    form = LoginForm()
    if form.validate_on_submit():
        normalized_username = normalize_username(form.username.data)
        try:
            user = db.session.scalar(
                select(User).where(User.normalized_username == normalized_username)
            )
        except SQLAlchemyError:
            db.session.rollback()
            current_app.logger.error("Sign-in account lookup failed.")
            flash("Sign-in is temporarily unavailable. Please try again.", "error")
            return render_template("auth/login.html", form=form), 503

        password_hash = user.password_hash if user else _DUMMY_PASSWORD_HASH
        password_matches = check_password_hash(password_hash, form.password.data)
        if user is not None and password_matches:
            login_user(user)
            session.permanent = True
            destination = _safe_next_url(request.args.get("next"))
            return redirect(destination or url_for("habits.today"))

        flash("Username or password is incorrect.", "error")

    return render_template("auth/login.html", form=form)


@auth_bp.post("/logout")
def logout():
    logout_user()
    flash("You have signed out.", "info")
    return redirect(url_for("auth.login"))
