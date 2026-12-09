from __future__ import annotations

import click
from flask import Flask
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import User
from .identity import normalize_username


def register_commands(app: Flask) -> None:
    @app.cli.command("create-user")
    def create_user() -> None:
        """Create an account interactively for an authorized operator."""
        username = click.prompt("Username").strip()
        normalized_username = normalize_username(username)
        if not normalized_username or len(username) > 64:
            raise click.ClickException("Enter a username of 1 to 64 characters.")

        password = click.prompt(
            "Initial password", hide_input=True, confirmation_prompt=True
        )
        if len(password) < 12:
            raise click.ClickException("Password must contain at least 12 characters.")

        user = User(
            username=username,
            normalized_username=normalized_username,
            password_hash=generate_password_hash(password),
        )
        try:
            if db.session.scalar(
                db.select(User).where(User.normalized_username == normalized_username)
            ):
                raise click.ClickException("That username is already provisioned.")
            db.session.add(user)
            db.session.commit()
        except click.ClickException:
            db.session.rollback()
            raise
        except IntegrityError as error:
            db.session.rollback()
            raise click.ClickException(
                "That username is already provisioned."
            ) from error
        except SQLAlchemyError as error:
            db.session.rollback()
            app.logger.error("Account provisioning failed due to a database error.")
            raise click.ClickException(
                "The account could not be created because of a database error."
            ) from error

        click.echo(f"Account {username!r} created.")
