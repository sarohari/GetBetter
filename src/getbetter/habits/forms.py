from __future__ import annotations

import re

from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField
from wtforms.fields.choices import SelectChoice
from wtforms.validators import InputRequired, Length, Optional

CATEGORIES = ("Health", "Fitness", "Hobbies", "Social")
SCHEDULE_TYPES = ("daily", "weekly")


class HabitForm(FlaskForm):
    name = StringField(
        "Habit name",
        filters=[lambda value: value.strip() if isinstance(value, str) else value],
        validators=[InputRequired(), Length(min=1, max=100)],
    )
    category = SelectField(
        "Category",
        choices=[
            SelectChoice("", "Choose a category"),
            *(SelectChoice(value, value) for value in CATEGORIES),
        ],
        validators=[InputRequired()],
    )
    description = StringField(
        "Description (optional)",
        filters=[lambda value: value.strip() if isinstance(value, str) else value],
        validators=[Optional(), Length(max=50)],
    )
    schedule_type = SelectField(
        "Schedule",
        choices=[
            SelectChoice("", "Choose a schedule"),
            SelectChoice("daily", "Daily"),
            SelectChoice("weekly", "Weekly target"),
        ],
        validators=[InputRequired()],
    )
    weekly_target = StringField("Weekly target", validators=[Optional()])
    submit = SubmitField("Save habit")

    def validate(self, extra_validators=None) -> bool:
        valid = super().validate(extra_validators=extra_validators)
        schedule_type = self.schedule_type.data
        target = self.weekly_target.data

        if schedule_type not in SCHEDULE_TYPES:
            if "schedule_type" not in self.schedule_type.errors:
                self.schedule_type.errors.append("Choose daily or weekly.")
            valid = False

        if schedule_type == "weekly":
            if not target or not re.fullmatch(r"[0-9]+", target):
                self.weekly_target.errors.append(
                    "Enter a whole-number target from 1 to 7."
                )
                valid = False
            elif not 1 <= int(target) <= 7:
                self.weekly_target.errors.append("Weekly target must be from 1 to 7.")
                valid = False
        elif target:
            self.weekly_target.errors.append(
                "Leave the weekly target blank for a daily schedule."
            )
            valid = False

        return valid

    @property
    def normalized_description(self) -> str | None:
        return self.description.data or None

    @property
    def normalized_weekly_target(self) -> int | None:
        if self.schedule_type.data == "weekly" and self.weekly_target.data:
            return int(self.weekly_target.data)
        return None
