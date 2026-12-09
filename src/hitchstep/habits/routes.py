from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta

from flask import (
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from ..extensions import db
from ..models import CheckIn, Habit
from . import habits_bp
from .forms import HabitForm
from .scheduling import current_date, current_week, parse_iso_date, recent_dates


def _owned_habit(habit_id: int) -> Habit:
    habit = db.session.scalar(
        select(Habit).where(
            Habit.id == habit_id,
            Habit.user_id == current_user.id,
        )
    )
    if habit is None:
        abort(404)
    return habit


def _owned_check_in(check_in_id: int) -> CheckIn:
    check_in = db.session.scalar(
        select(CheckIn)
        .join(Habit)
        .where(
            CheckIn.id == check_in_id,
            Habit.user_id == current_user.id,
        )
    )
    if check_in is None:
        abort(404)
    return check_in


def _commit_or_error(action: str) -> bool:
    try:
        db.session.commit()
        return True
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.error("Database operation failed: %s", action)
        flash("The change could not be saved. Please try again.", "error")
        return False


def _form_habit(form: HabitForm, habit: Habit | None = None) -> Habit:
    target = habit or Habit(user_id=current_user.id)
    target.name = form.name.data
    target.category = form.category.data
    target.description = form.normalized_description
    target.schedule_type = form.schedule_type.data
    target.weekly_target = form.normalized_weekly_target
    return target


@habits_bp.get("/")
@login_required
def today():
    today_date = current_date()
    from ..rewards.routes import homepage_reward_summaries

    week_start, week_end = current_week(today_date)
    habits = db.session.scalars(
        select(Habit)
        .where(Habit.user_id == current_user.id, Habit.status == "active")
        .order_by(Habit.created_at, Habit.id)
    ).all()

    check_ins = db.session.scalars(
        select(CheckIn)
        .join(Habit)
        .where(
            Habit.user_id == current_user.id,
            Habit.status == "active",
            CheckIn.date >= week_start,
            CheckIn.date <= week_end,
        )
    ).all()
    by_habit: dict[int, list[CheckIn]] = defaultdict(list)
    for check_in in check_ins:
        by_habit[check_in.habit_id].append(check_in)

    due_habits = []
    for habit in habits:
        habit_check_ins = by_habit[habit.id]
        today_check_in = next(
            (item for item in habit_check_ins if item.date == today_date), None
        )
        weekly_count = len({item.date for item in habit_check_ins})
        if habit.schedule_type == "weekly" and weekly_count >= habit.weekly_target:
            continue
        due_habits.append(
            {
                "habit": habit,
                "today_check_in": today_check_in,
                "weekly_count": weekly_count,
            }
        )

    return render_template(
        "habits/today.html",
        habits=due_habits,
        has_active_habits=bool(habits),
        reward_summaries=homepage_reward_summaries(current_user.id, today_date),
        today=today_date,
        week_start=week_start,
    )


@habits_bp.get("/habits/manage")
@login_required
def manage():
    habits = db.session.scalars(
        select(Habit)
        .where(Habit.user_id == current_user.id)
        .order_by(Habit.created_at.desc(), Habit.id.desc())
    ).all()
    return render_template("habits/manage.html", habits=habits)


@habits_bp.route("/habits/new", methods=["GET", "POST"])
@login_required
def create():
    form = HabitForm()
    if form.validate_on_submit():
        db.session.add(_form_habit(form))
        if _commit_or_error("create habit"):
            flash("Habit created.", "success")
            return redirect(url_for("habits.today"))
    return render_template("habits/form.html", form=form, title="Create a habit")


@habits_bp.route("/habits/<int:habit_id>/edit", methods=["GET", "POST"])
@login_required
def edit(habit_id: int):
    habit = _owned_habit(habit_id)
    form = HabitForm(obj=habit)
    if request.method == "GET":
        form.weekly_target.data = (
            str(habit.weekly_target) if habit.weekly_target is not None else ""
        )
    if form.validate_on_submit():
        _form_habit(form, habit)
        if _commit_or_error("edit habit"):
            flash("Habit updated.", "success")
            return redirect(url_for("habits.today"))
    return render_template(
        "habits/form.html", form=form, title="Edit habit", habit=habit
    )


def _change_status(habit_id: int, expected: str | tuple[str, ...], target: str) -> str:
    habit = _owned_habit(habit_id)
    expected_states = (expected,) if isinstance(expected, str) else expected
    if habit.status not in expected_states:
        flash("This habit cannot be changed from its current state.", "error")
        return redirect(url_for("habits.today"))
    habit.status = target
    if _commit_or_error(f"change habit status to {target}"):
        flash(f"Habit {target}.", "success")
    return redirect(url_for("habits.today"))


@habits_bp.post("/habits/<int:habit_id>/pause")
@login_required
def pause(habit_id: int):
    return _change_status(habit_id, "active", "paused")


@habits_bp.post("/habits/<int:habit_id>/resume")
@login_required
def resume(habit_id: int):
    return _change_status(habit_id, "paused", "active")


@habits_bp.post("/habits/<int:habit_id>/archive")
@login_required
def archive(habit_id: int):
    return _change_status(habit_id, ("active", "paused"), "archived")


@habits_bp.get("/habits/<int:habit_id>/delete")
@login_required
def confirm_delete(habit_id: int):
    from ..models import PersonalReward, PersonalRewardTarget

    habit = _owned_habit(habit_id)
    linked_rewards = db.session.execute(
        select(PersonalRewardTarget, PersonalReward)
        .join(PersonalReward)
        .where(
            PersonalRewardTarget.habit_id == habit.id,
            PersonalReward.user_id == current_user.id,
        )
        .order_by(PersonalReward.start_date, PersonalReward.id)
    ).all()
    return render_template(
        "habits/delete.html",
        habit=habit,
        linked_rewards=linked_rewards,
        today=current_date(),
    )


@habits_bp.post("/habits/<int:habit_id>/delete")
@login_required
def delete(habit_id: int):
    from ..models import PersonalReward, PersonalRewardTarget

    habit = _owned_habit(habit_id)
    linked_reward = db.session.scalar(
        select(PersonalRewardTarget.id)
        .join(PersonalReward)
        .where(
            PersonalRewardTarget.habit_id == habit.id,
            PersonalReward.user_id == current_user.id,
        )
        .limit(1)
    )
    if linked_reward is not None:
        flash(
            "Remove this habit from every reward before deleting it.",
            "error",
        )
        return redirect(url_for("habits.confirm_delete", habit_id=habit.id))
    if request.form.get("confirm") != "yes":
        flash("Confirm deletion to permanently remove this habit.", "error")
        return redirect(url_for("habits.confirm_delete", habit_id=habit.id))
    db.session.delete(habit)
    if _commit_or_error("delete habit"):
        flash("Habit and its check-ins were deleted.", "success")
        return redirect(url_for("habits.today"))
    return redirect(url_for("habits.confirm_delete", habit_id=habit.id))


@habits_bp.post("/habits/<int:habit_id>/check-ins")
@login_required
def check_in(habit_id: int):
    habit = _owned_habit(habit_id)
    if habit.status != "active":
        flash("Only active habits can be checked in.", "error")
        return redirect(url_for("habits.today"))

    raw_date = request.form.get("date", "")
    target_date = current_date() if not raw_date else parse_iso_date(raw_date)
    if target_date is None or target_date > current_date():
        flash("Choose a valid date that is today or earlier.", "error")
        return redirect(url_for("habits.today"))

    check_in_id = request.form.get("check_in_id", "").strip()
    if check_in_id:
        try:
            original_check_in = _owned_check_in(int(check_in_id))
        except ValueError:
            abort(404)
        if original_check_in.habit_id != habit.id or habit.status != "active":
            abort(404)
        if original_check_in.date == target_date:
            flash("This habit is already complete for that date.", "info")
            return redirect(url_for("habits.today"))
        conflict = db.session.scalar(
            select(CheckIn.id).where(
                CheckIn.habit_id == habit.id,
                CheckIn.date == target_date,
                CheckIn.id != original_check_in.id,
            )
        )
        if conflict is not None:
            flash("A completion is already recorded for that date.", "error")
            return redirect(url_for("habits.today"))
        original_check_in.date = target_date
        action = "correct check-in"
    else:
        existing = db.session.scalar(
            select(CheckIn).where(
                CheckIn.habit_id == habit.id,
                CheckIn.date == target_date,
            )
        )
        if existing is not None:
            flash("This habit is already complete for that date.", "info")
            return redirect(url_for("habits.today"))
        db.session.add(CheckIn(habit_id=habit.id, date=target_date))
        action = "record check-in"

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        existing = db.session.scalar(
            select(CheckIn.id).where(
                CheckIn.habit_id == habit.id,
                CheckIn.date == target_date,
            )
        )
        if existing is not None and not check_in_id:
            flash("This habit is already complete for that date.", "info")
        elif existing is not None:
            flash("A completion is already recorded for that date.", "error")
        else:
            current_app.logger.error("Database operation failed: %s", action)
            flash("The change could not be saved. Please try again.", "error")
        return redirect(url_for("habits.today"))
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.error("Database operation failed: %s", action)
        flash("The change could not be saved. Please try again.", "error")
        return redirect(url_for("habits.today"))
    else:
        flash(
            "Check-in recorded." if not check_in_id else "Check-in date updated.",
            "success",
        )
    return redirect(url_for("habits.today"))


@habits_bp.post("/check-ins/<int:check_in_id>/undo")
@login_required
def undo_check_in(check_in_id: int):
    check_in = _owned_check_in(check_in_id)
    if check_in.habit.status != "active":
        flash("Check-ins for paused or archived habits cannot be undone.", "error")
        return redirect(url_for("habits.today"))
    db.session.delete(check_in)
    if _commit_or_error("undo check-in"):
        flash("Check-in undone.", "success")
    return redirect(url_for("habits.today"))


@habits_bp.get("/progress")
@login_required
def progress():
    period_values = request.args.getlist("period")
    if len(period_values) > 1 or (
        period_values and period_values[0] not in {"7", "30", "90"}
    ):
        abort(400)
    period = int(period_values[0]) if period_values else 30
    today_date = current_date()
    dates = recent_dates(days=period, today=today_date)
    week_start, _week_end = current_week(today_date)
    habits = db.session.scalars(
        select(Habit)
        .where(
            Habit.user_id == current_user.id,
            Habit.status.in_(("active", "paused", "archived")),
        )
        .order_by(Habit.created_at, Habit.id)
    ).all()
    if not habits:
        return render_template(
            "habits/progress.html",
            rows=[],
            dates=dates,
            period=period,
            period_options=(7, 30, 90),
        )

    check_ins = db.session.scalars(
        select(CheckIn)
        .join(Habit)
        .where(
            Habit.user_id == current_user.id,
            CheckIn.date >= min(dates[0], week_start),
            CheckIn.date <= today_date,
        )
    ).all()
    date_set = set(dates)
    selected_check_ins = {
        (item.habit_id, item.date): item
        for item in check_ins
        if item.date in date_set
    }
    daily_habit_ids: dict[date, set[int]] = defaultdict(set)
    weekly_dates: dict[int, set[date]] = defaultdict(set)
    for item in check_ins:
        if item.date in date_set:
            daily_habit_ids[item.date].add(item.habit_id)
        if item.date >= week_start:
            weekly_dates[item.habit_id].add(item.date)

    daily_totals = [
        {"date": day, "count": len(daily_habit_ids[day])}
        for day in dates
    ]
    max_daily_total = max((item["count"] for item in daily_totals), default=0)
    trend = [
        {
            **item,
            "bar_height": (
                max(8, round(item["count"] / max_daily_total * 100))
                if item["count"] and max_daily_total
                else 0
            ),
            "show_label": index == 0 or index % 14 == 0 or index == len(dates) - 1,
        }
        for index, item in enumerate(daily_totals)
    ]
    heatmap_start = dates[0] - timedelta(days=dates[0].weekday())
    heatmap = [
        {
            "date": item["date"],
            "count": item["count"],
            "column": ((item["date"] - heatmap_start).days // 7) + 1,
            "row": item["date"].weekday() + 1,
            "level": (
                0
                if item["count"] == 0
                else 1
                if item["count"] == 1
                else 2
                if item["count"] <= 3
                else 3
            ),
        }
        for item in daily_totals
    ]

    active_habits = [habit for habit in habits if habit.status == "active"]
    weekly_habits = [
        habit
        for habit in active_habits
        if habit.schedule_type == "weekly" and habit.weekly_target is not None
    ]
    weekly_count = sum(len(weekly_dates[habit.id]) for habit in weekly_habits)
    weekly_target = sum(habit.weekly_target for habit in weekly_habits)
    weekly_targets_met = bool(weekly_habits) and all(
        len(weekly_dates[habit.id]) >= habit.weekly_target
        for habit in weekly_habits
    )
    completion_count = len(selected_check_ins)
    milestone = None
    if weekly_targets_met:
        milestone = "You met all your active weekly targets this week."
    elif completion_count >= 10:
        milestone = f"You recorded {completion_count} completions in this period."

    rows = [
        {
            "habit": habit,
            "completion_count": sum(
                habit.id == habit_id for habit_id, _day in selected_check_ins
            ),
            "daily_status": [
                (day, (habit.id, day) in selected_check_ins) for day in dates
            ],
            "check_in_ids": {
                day: selected_check_ins[(habit.id, day)].id
                for day in dates
                if (habit.id, day) in selected_check_ins
            },
            "weekly_count": len(weekly_dates[habit.id]),
        }
        for habit in habits
    ]
    return render_template(
        "habits/progress.html",
        rows=rows,
        dates=dates,
        period=period,
        period_options=(7, 30, 90),
        completion_count=completion_count,
        active_habit_count=len(active_habits),
        daily_totals=daily_totals,
        trend=trend,
        heatmap=heatmap,
        heatmap_columns=max(cell["column"] for cell in heatmap),
        weekly_habit_count=len(weekly_habits),
        weekly_count=weekly_count,
        weekly_target=weekly_target,
        weekly_progress_value=min(weekly_count, weekly_target),
        milestone=milestone,
    )
