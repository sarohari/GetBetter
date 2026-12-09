from __future__ import annotations

import re
from datetime import UTC, datetime

from flask import abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import and_, func, or_, select
from sqlalchemy.exc import SQLAlchemyError
from wtforms import SelectChoice

from ..extensions import db
from ..habits.scheduling import current_date, parse_iso_date
from ..models import CheckIn, Habit, PersonalReward, PersonalRewardTarget
from . import rewards_bp
from .forms import PersonalRewardForm

TERMINAL_OUTCOMES = {"earned", "consolation", "not_obtained"}
MINIMUM_NUMBER = re.compile(r"[0-9]+")


def _owned_reward(reward_id: int) -> PersonalReward:
    reward = db.session.scalar(
        select(PersonalReward).where(
            PersonalReward.id == reward_id,
            PersonalReward.user_id == current_user.id,
        )
    )
    if reward is None:
        abort(404)
    return reward


def _commit_or_error(action: str) -> bool:
    try:
        db.session.commit()
        return True
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Database operation failed: %s", action)
        flash("The change could not be saved. Please try again.", "error")
        return False


def _add_error(field, message: str) -> None:
    field.errors.append(message)


def _available_habits() -> list[Habit]:
    return db.session.scalars(
        select(Habit)
        .where(
            Habit.user_id == current_user.id,
            Habit.status.in_(("active", "paused", "archived")),
        )
        .order_by(Habit.created_at, Habit.id)
    ).all()


def _set_habit_choices(form: PersonalRewardForm, habits: list[Habit]) -> None:
    choices = [
        SelectChoice("0", "Choose a habit"),
        *(SelectChoice(str(habit.id), habit.name) for habit in habits),
    ]
    for entry in form.targets:
        entry.form.habit_id.choices = choices


def _set_form_data(form: PersonalRewardForm, reward: PersonalReward) -> None:
    form.description.data = reward.description
    form.start_date.data = reward.start_date.isoformat()
    form.end_date.data = reward.end_date.isoformat()
    form.success_mode.data = reward.success_mode
    form.required_target_count.data = (
        str(reward.required_target_count)
        if reward.success_mode == "minimum"
        else ""
    )
    form.targets.entries = []
    for target in reward.targets:
        form.targets.append_entry(
            {
                "target_id": str(target.id),
                "habit_id": target.habit_id or 0,
                "required_days": str(target.required_days),
            }
        )


def _validate_reward_form(
    form: PersonalRewardForm,
    habits: list[Habit],
    *,
    existing_targets: dict[int, PersonalRewardTarget] | None = None,
) -> tuple[bool, list[tuple[Habit, int, PersonalRewardTarget | None]], int | None]:
    valid = form.validate()
    habit_by_id = {habit.id: habit for habit in habits}
    selected: list[tuple[Habit, int, PersonalRewardTarget | None]] = []
    used_target_ids: set[int] = set()
    used_habit_ids: set[int] = set()

    start_date = parse_iso_date(form.start_date.data or "")
    end_date = parse_iso_date(form.end_date.data or "")
    if start_date is None:
        _add_error(form.start_date, "Enter a valid start date.")
        valid = False
    elif start_date < current_date():
        _add_error(form.start_date, "Start date must be today or later.")
        valid = False
    if end_date is None:
        _add_error(form.end_date, "Enter a valid end date.")
        valid = False
    if start_date is not None and end_date is not None and end_date < start_date:
        _add_error(form.end_date, "End date must be on or after the start date.")
        valid = False

    period_days = (
        (end_date - start_date).days + 1
        if start_date is not None and end_date is not None and end_date >= start_date
        else None
    )

    for entry in form.targets:
        target_form = entry.form
        raw_target_id = (target_form.target_id.data or "").strip()
        existing_target = None
        if raw_target_id:
            if not raw_target_id.isdecimal():
                _add_error(target_form.target_id, "Choose a valid target.")
                valid = False
            else:
                target_id = int(raw_target_id)
                existing_target = (existing_targets or {}).get(target_id)
                if existing_target is None or target_id in used_target_ids:
                    _add_error(target_form.target_id, "Choose a valid target.")
                    valid = False
                else:
                    used_target_ids.add(target_id)

        habit = habit_by_id.get(target_form.habit_id.data)
        if habit is None:
            _add_error(target_form.habit_id, "Choose one of your habits.")
            valid = False
        elif habit.id in used_habit_ids:
            _add_error(
                target_form.habit_id,
                "Choose a different habit for each target.",
            )
            valid = False
        else:
            used_habit_ids.add(habit.id)

        raw_days = (target_form.required_days.data or "").strip()
        required_days = None
        if not MINIMUM_NUMBER.fullmatch(raw_days):
            _add_error(target_form.required_days, "Enter a positive whole number.")
            valid = False
        else:
            required_days = int(raw_days)
            if required_days < 1:
                _add_error(target_form.required_days, "Enter at least one day.")
                valid = False
            elif period_days is not None and required_days > period_days:
                _add_error(
                    target_form.required_days,
                    f"Target cannot exceed the {period_days}-day reward period.",
                )
                valid = False

        if habit is not None and required_days is not None:
            selected.append((habit, required_days, existing_target))

    if not form.targets.entries:
        _add_error(form.description, "Add at least one habit target.")
        valid = False

    if form.success_mode.data == "minimum":
        raw_required = (form.required_target_count.data or "").strip()
        if not MINIMUM_NUMBER.fullmatch(raw_required):
            _add_error(
                form.required_target_count,
                "Enter a whole number of targets to meet.",
            )
            valid = False
            required_target_count = None
        else:
            required_target_count = int(raw_required)
            if not 1 <= required_target_count <= len(form.targets.entries):
                _add_error(
                    form.required_target_count,
                    f"Choose a number from 1 to {len(form.targets.entries)}.",
                )
                valid = False
    else:
        required_target_count = len(form.targets.entries)

    if len(selected) != len(form.targets.entries):
        valid = False
    return valid, selected, required_target_count


def _project_rewards(
    rewards: list[PersonalReward], user_id: int, today
) -> list[dict]:
    if not rewards:
        return []

    target_rows = [target for reward in rewards for target in reward.targets]
    current_counts: dict[int, int] = {}
    if target_rows:
        count_rows = db.session.execute(
            select(
                PersonalRewardTarget.id,
                func.count(func.distinct(CheckIn.date)),
            )
            .join(
                PersonalReward,
                PersonalReward.id == PersonalRewardTarget.reward_id,
            )
            .outerjoin(
                CheckIn,
                and_(
                    CheckIn.habit_id == PersonalRewardTarget.habit_id,
                    CheckIn.date >= PersonalReward.start_date,
                    CheckIn.date <= PersonalReward.end_date,
                ),
            )
            .where(
                PersonalReward.user_id == user_id,
                PersonalRewardTarget.id.in_([target.id for target in target_rows]),
            )
            .group_by(PersonalRewardTarget.id)
        ).all()
        current_counts = {target_id: count for target_id, count in count_rows}

    projected = []
    for reward in rewards:
        target_views = []
        for target in reward.targets:
            completed_days = (
                target.completed_days_at_resolution
                if reward.resolved_at is not None
                else current_counts.get(target.id, 0)
            )
            completed_days = completed_days or 0
            target_views.append(
                {
                    "target": target,
                    "habit_name": (
                        target.habit_name_snapshot
                        if target.habit_id is None
                        else target.habit.name
                    ),
                    "completed_days": completed_days,
                    "required_days": target.required_days,
                    "met": completed_days >= target.required_days,
                    "progress_fraction": min(
                        completed_days / target.required_days,
                        1.0,
                    ),
                }
            )

        targets_met = sum(item["met"] for item in target_views)
        success_met = targets_met >= reward.required_target_count
        overall_progress = (
            100 * sum(item["progress_fraction"] for item in target_views)
            / len(target_views)
        )
        is_finalized = reward.outcome in TERMINAL_OUTCOMES
        target_views.sort(key=lambda item: item["target"].id)
        projected.append(
            {
                "reward": reward,
                "targets": target_views,
                "targets_met": targets_met,
                "success_met": success_met,
                "overall_progress": overall_progress,
                "suggest_consolation": (
                    reward.outcome == "awaiting_decision" and overall_progress >= 90
                ),
                "is_upcoming": reward.resolved_at is None and reward.start_date > today,
                "is_active": (
                    reward.resolved_at is None
                    and reward.start_date <= today <= reward.end_date
                ),
                "is_ended_unresolved": (
                    reward.resolved_at is None and reward.end_date < today
                ),
                "is_awaiting_decision": reward.outcome == "awaiting_decision",
                "is_finalized": is_finalized,
                "can_resolve": reward.resolved_at is None and reward.end_date < today,
            }
        )
    return projected


def _reward_list(user_id: int) -> list[PersonalReward]:
    return db.session.scalars(
        select(PersonalReward)
        .where(PersonalReward.user_id == user_id)
        .order_by(PersonalReward.start_date, PersonalReward.id)
    ).all()


def homepage_reward_summaries(user_id: int, today) -> list[dict]:
    rewards = db.session.scalars(
        select(PersonalReward)
        .where(
            PersonalReward.user_id == user_id,
            or_(
                PersonalReward.outcome.is_(None),
                PersonalReward.outcome == "awaiting_decision",
            ),
        )
        .order_by(PersonalReward.start_date, PersonalReward.id)
    ).all()
    return _project_rewards(rewards, user_id, today)


def _render_reward_form(
    form: PersonalRewardForm,
    habits: list[Habit],
    *,
    title: str,
    reward: PersonalReward | None = None,
    today=None,
):
    _set_habit_choices(form, habits)
    return render_template(
        "rewards/form.html",
        form=form,
        title=title,
        reward=reward,
        today=today or current_date(),
    )


@rewards_bp.get("")
@login_required
def index():
    today = current_date()
    rewards = _reward_list(current_user.id)
    return render_template(
        "rewards/index.html",
        rewards=_project_rewards(rewards, current_user.id, today),
        today=today,
    )


@rewards_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    form = PersonalRewardForm()
    habits = _available_habits()
    _set_habit_choices(form, habits)
    if request.method == "POST" and request.form.get("action") == "add_target":
        form.targets.append_entry()
        _set_habit_choices(form, habits)
        return _render_reward_form(form, habits, title="Create a reward")

    if form.validate_on_submit():
        valid, targets, required_target_count = _validate_reward_form(form, habits)
        if valid and required_target_count is not None:
            reward = PersonalReward(
                user_id=current_user.id,
                description=form.description.data,
                start_date=parse_iso_date(form.start_date.data),
                end_date=parse_iso_date(form.end_date.data),
                success_mode=form.success_mode.data,
                required_target_count=required_target_count,
            )
            for habit, required_days, _existing in targets:
                reward.targets.append(
                    PersonalRewardTarget(
                        habit=habit,
                        habit_name_snapshot=habit.name,
                        required_days=required_days,
                    )
                )
            db.session.add(reward)
            if _commit_or_error("create personal reward"):
                flash("Reward created.", "success")
                return redirect(url_for("rewards.detail", reward_id=reward.id))

    return _render_reward_form(form, habits, title="Create a reward")


@rewards_bp.route("/<int:reward_id>/edit", methods=["GET", "POST"])
@login_required
def edit(reward_id: int):
    reward = _owned_reward(reward_id)
    today = current_date()
    if reward.resolved_at is not None or reward.start_date <= today:
        flash("Reward criteria can only be edited before the period begins.", "error")
        return redirect(url_for("rewards.detail", reward_id=reward.id))

    form = PersonalRewardForm()
    if request.method == "GET":
        _set_form_data(form, reward)
    habits = _available_habits()
    _set_habit_choices(form, habits)

    if request.method == "POST" and request.form.get("action") == "add_target":
        form.targets.append_entry()
        return _render_reward_form(
            form,
            habits,
            title="Edit reward",
            reward=reward,
            today=today,
        )

    if form.validate_on_submit():
        existing_targets = {target.id: target for target in reward.targets}
        valid, targets, required_target_count = _validate_reward_form(
            form,
            habits,
            existing_targets=existing_targets,
        )
        if valid and required_target_count is not None:
            reward.description = form.description.data
            reward.start_date = parse_iso_date(form.start_date.data)
            reward.end_date = parse_iso_date(form.end_date.data)
            reward.success_mode = form.success_mode.data
            reward.required_target_count = required_target_count
            retained_target_ids = set()
            for habit, required_days, existing_target in targets:
                if existing_target is None:
                    target = PersonalRewardTarget(
                        reward=reward,
                        habit=habit,
                        habit_name_snapshot=habit.name,
                        required_days=required_days,
                    )
                    db.session.add(target)
                else:
                    existing_target.habit = habit
                    existing_target.habit_name_snapshot = habit.name
                    existing_target.required_days = required_days
                    retained_target_ids.add(existing_target.id)
            for target in existing_targets.values():
                if target.id not in retained_target_ids:
                    db.session.delete(target)
            if _commit_or_error("edit personal reward"):
                flash("Reward updated.", "success")
                return redirect(url_for("rewards.detail", reward_id=reward.id))

    return _render_reward_form(
        form,
        habits,
        title="Edit reward",
        reward=reward,
        today=today,
    )


@rewards_bp.get("/<int:reward_id>")
@login_required
def detail(reward_id: int):
    reward = _owned_reward(reward_id)
    today = current_date()
    reward_view = _project_rewards([reward], current_user.id, today)[0]
    return render_template("rewards/detail.html", item=reward_view, today=today)


@rewards_bp.post("/<int:reward_id>/resolve")
@login_required
def resolve(reward_id: int):
    reward = _owned_reward(reward_id)
    today = current_date()
    if reward.end_date >= today:
        flash("This reward can be reviewed after its end date.", "error")
        return redirect(url_for("rewards.detail", reward_id=reward.id))
    if reward.resolved_at is not None:
        flash("This reward has already been reviewed.", "info")
        return redirect(url_for("rewards.detail", reward_id=reward.id))

    item = _project_rewards([reward], current_user.id, today)[0]
    for target_view in item["targets"]:
        target_view["target"].completed_days_at_resolution = target_view[
            "completed_days"
        ]
    now = datetime.now(UTC)
    reward.resolved_at = now
    if item["success_met"]:
        reward.outcome = "earned"
        reward.finalized_at = now
    else:
        reward.outcome = "awaiting_decision"
    if _commit_or_error("resolve personal reward"):
        flash(
            "Reward earned."
            if reward.outcome == "earned"
            else "Your progress is ready to review.",
            "success",
        )
    return redirect(url_for("rewards.detail", reward_id=reward.id))


@rewards_bp.post("/<int:reward_id>/outcome")
@login_required
def choose_outcome(reward_id: int):
    reward = _owned_reward(reward_id)
    outcome = request.form.get("outcome", "")
    if reward.outcome != "awaiting_decision" or outcome not in {
        "consolation",
        "not_obtained",
    }:
        flash("Choose an available outcome for this reward.", "error")
        return redirect(url_for("rewards.detail", reward_id=reward.id))

    reward.outcome = outcome
    reward.finalized_at = datetime.now(UTC)
    if _commit_or_error("finalize personal reward outcome"):
        flash(
            "Consolation reward recorded."
            if outcome == "consolation"
            else "Reward marked not obtained.",
            "success",
        )
    return redirect(url_for("rewards.detail", reward_id=reward.id))


@rewards_bp.post("/<int:reward_id>/targets/<int:target_id>/remove")
@login_required
def remove_target(reward_id: int, target_id: int):
    reward = _owned_reward(reward_id)
    target = db.session.scalar(
        select(PersonalRewardTarget).where(
            PersonalRewardTarget.id == target_id,
            PersonalRewardTarget.reward_id == reward.id,
        )
    )
    if target is None:
        abort(404)

    today = current_date()
    if reward.resolved_at is None and today < reward.start_date:
        remaining_count = len(reward.targets) - 1
        if remaining_count < 1:
            flash("A reward must keep at least one habit target.", "error")
            return redirect(url_for("rewards.edit", reward_id=reward.id))
        if reward.success_mode == "all":
            reward.required_target_count = remaining_count
        else:
            raw_required = request.form.get("required_target_count", "").strip()
            if raw_required:
                if not MINIMUM_NUMBER.fullmatch(raw_required):
                    flash("Enter a valid minimum number of targets.", "error")
                    return redirect(url_for("rewards.edit", reward_id=reward.id))
                new_required = int(raw_required)
            else:
                new_required = reward.required_target_count
            if not 1 <= new_required <= remaining_count:
                flash(
                    f"Set the minimum to 1–{remaining_count} before removing "
                    "this target.",
                    "error",
                )
                return redirect(url_for("rewards.edit", reward_id=reward.id))
            reward.required_target_count = new_required
        db.session.delete(target)
        if _commit_or_error("remove upcoming reward target"):
            flash("Target removed from the upcoming reward.", "success")
        return redirect(url_for("rewards.edit", reward_id=reward.id))

    if (
        reward.outcome in TERMINAL_OUTCOMES
        and reward.resolved_at is not None
        and reward.finalized_at is not None
    ):
        if target.habit_id is None:
            flash("This target is already unlinked from its habit.", "info")
            return redirect(url_for("rewards.detail", reward_id=reward.id))
        target.habit = None
        if _commit_or_error("unlink finalized reward target"):
            flash("Habit unlinked; the reward result is preserved.", "success")
        return redirect(url_for("rewards.detail", reward_id=reward.id))

    flash(
        "Targets are locked until the reward is finalized.",
        "error",
    )
    return redirect(url_for("rewards.detail", reward_id=reward.id))
