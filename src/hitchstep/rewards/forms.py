from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import (
    FieldList,
    Form,
    FormField,
    HiddenField,
    SelectChoice,
    SelectField,
    StringField,
)
from wtforms.validators import InputRequired, Length


class RewardTargetForm(Form):
    target_id = HiddenField()
    habit_id = SelectField(
        "Habit",
        coerce=int,
        validate_choice=False,
        validators=[InputRequired()],
    )
    required_days = StringField(
        "Required completion days", validators=[InputRequired()]
    )


class PersonalRewardForm(FlaskForm):
    description = StringField(
        "Reward",
        filters=[lambda value: value.strip() if isinstance(value, str) else value],
        validators=[InputRequired(), Length(max=120)],
    )
    start_date = StringField("Start date", validators=[InputRequired()])
    end_date = StringField("End date", validators=[InputRequired()])
    success_mode = SelectField(
        "Success rule",
        choices=[
            SelectChoice("all", "Meet every target"),
            SelectChoice("minimum", "Meet a minimum number of targets"),
        ],
        validators=[InputRequired()],
    )
    required_target_count = StringField("Minimum targets to meet")
    targets = FieldList(FormField(RewardTargetForm), min_entries=1)
