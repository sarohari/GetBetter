from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import InputRequired, Length


class LoginForm(FlaskForm):
    username = StringField(
        "Username",
        filters=[lambda value: value.strip() if isinstance(value, str) else value],
        validators=[InputRequired(), Length(max=64)],
    )
    password = PasswordField("Password", validators=[InputRequired()])
    submit = SubmitField("Sign in")
