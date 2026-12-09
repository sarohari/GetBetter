from __future__ import annotations

from collections import defaultdict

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
    habit = _owned_habit(habit_id)
    return render_template("habits/delete.html", habit=habit)


@habits_bp.post("/habits/<int:habit_id>/delete")
@login_required
def delete(habit_id: int):
    habit = _owned_habit(habit_id)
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
    today_date = current_date()
    dates = recent_dates(today=today_date)
    week_start, week_end = current_week(today_date)
    habits = db.session.scalars(
        select(Habit)
        .where(
            Habit.user_id == current_user.id,
            Habit.status.in_(("active", "archived")),
        )
        .order_by(Habit.created_at, Habit.id)
    ).all()
    if not habits:
        return render_template("habits/progress.html", rows=[], dates=dates)

    habit_ids = [habit.id for habit in habits]
    all_check_ins = db.session.scalars(
        select(CheckIn).where(
            CheckIn.habit_id.in_(habit_ids),
            CheckIn.date >= dates[0],
            CheckIn.date <= dates[-1],
        )
    ).all()
    week_check_ins = db.session.scalars(
        select(CheckIn).where(
            CheckIn.habit_id.in_(habit_ids),
            CheckIn.date >= week_start,
            CheckIn.date <= week_end,
        )
    ).all()
    by_habit_date = {(item.habit_id, item.date) for item in all_check_ins}
    weekly_counts: dict[int, int] = defaultdict(int)
    for item in week_check_ins:
        weekly_counts[item.habit_id] += 1

    rows = [
        {
            "habit": habit,
            "daily_status": [(day, (habit.id, day) in by_habit_date) for day in dates],
            "check_in_ids": {
                item.date: item.id
                for item in all_check_ins
                if item.habit_id == habit.id
            },
            "weekly_count": weekly_counts[habit.id],
        }
        for habit in habits
    ]
    return render_template("habits/progress.html", rows=rows, dates=dates)
