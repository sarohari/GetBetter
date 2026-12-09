from __future__ import annotations

from datetime import UTC, date, timedelta

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from hitchstep.extensions import db
from hitchstep.habits.scheduling import current_date, current_week, parse_iso_date
from hitchstep.models import CheckIn, Habit


def sign_in(client, username="TestUser"):
    response = client.post(
        "/login",
        data={"username": username, "password": "correct horse battery"},
    )
    assert response.status_code == 302


def today_for(app):
    with app.app_context():
        return current_date()


@pytest.mark.parametrize(
    ("category", "schedule", "target"),
    [
        ("Health", "daily", ""),
        ("Fitness", "weekly", "1"),
        ("Hobbies", "weekly", "7"),
        ("Social", "daily", ""),
    ],
)
def test_create_habit_persists_valid_values(
    app, client, add_user, category, schedule, target
):
    user = add_user()
    sign_in(client)
    response = client.post(
        "/habits/new",
        data={
            "name": "  Try something  ",
            "category": category,
            "description": "  short note  ",
            "schedule_type": schedule,
            "weekly_target": target,
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Habit created." in response.data
    with app.app_context():
        habit = db.session.scalar(select(Habit))
        assert habit is not None
        assert habit.user_id == user.id
        assert habit.name == "Try something"
        assert habit.description == "short note"
        assert habit.category == category
        assert habit.schedule_type == schedule
        assert habit.weekly_target == (int(target) if target else None)
        assert habit.status == "active"


@pytest.mark.parametrize(
    ("changes", "expected_error"),
    [
        ({"name": "   "}, b"Name"),
        ({"name": "x" * 101}, b"100 characters"),
        ({"category": "Unknown"}, b"category"),
        ({"description": "x" * 51}, b"50 characters"),
        ({"schedule_type": "weekly", "weekly_target": ""}, b"whole-number"),
        ({"schedule_type": "weekly", "weekly_target": "0"}, b"from 1 to 7"),
        ({"schedule_type": "weekly", "weekly_target": "8"}, b"from 1 to 7"),
        ({"schedule_type": "weekly", "weekly_target": "1.5"}, b"whole-number"),
        (
            {"schedule_type": "daily", "weekly_target": "2"},
            b"Leave the weekly target blank",
        ),
    ],
)
def test_invalid_habit_input_does_not_create_record(
    app, client, add_user, changes, expected_error
):
    add_user()
    sign_in(client)
    data = {
        "name": "Valid name",
        "category": "Hobbies",
        "description": "",
        "schedule_type": "daily",
        "weekly_target": "",
    }
    data.update(changes)
    response = client.post("/habits/new", data=data)
    assert response.status_code == 200
    assert expected_error.lower() in response.data.lower()
    with app.app_context():
        assert db.session.scalar(select(func.count(Habit.id))) == 0


def test_blank_description_is_absent_and_duplicate_names_are_allowed(
    app, client, add_user
):
    add_user()
    sign_in(client)
    for _ in range(2):
        response = client.post(
            "/habits/new",
            data={
                "name": "Repeat",
                "category": "Social",
                "description": " ",
                "schedule_type": "daily",
                "weekly_target": "",
            },
            follow_redirects=True,
        )
        assert response.status_code == 200
    with app.app_context():
        records = db.session.scalars(select(Habit)).all()
        assert len(records) == 2
        assert all(record.description is None for record in records)


def test_fifty_character_description_is_accepted(client, add_user):
    add_user()
    sign_in(client)
    response = client.post(
        "/habits/new",
        data={
            "name": "Valid",
            "category": "Health",
            "description": "x" * 50,
            "schedule_type": "daily",
            "weekly_target": "",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Habit created." in response.data


def test_database_failure_does_not_report_habit_creation_success(
    app, client, add_user, monkeypatch
):
    add_user()
    sign_in(client)

    def fail_commit():
        raise SQLAlchemyError("simulated storage outage")

    with app.app_context():
        monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        "/habits/new",
        data={
            "name": "No partial write",
            "category": "Health",
            "schedule_type": "daily",
            "weekly_target": "",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"could not be saved" in response.data
    assert b"Habit created." not in response.data
    with app.app_context():
        assert db.session.scalar(select(func.count(Habit.id))) == 0


def test_create_requires_login_and_owner_cannot_be_forged(app, client, add_user):
    first = add_user(username="First")
    second = add_user(username="Second")
    response = client.post(
        "/habits/new",
        data={
            "name": "Private",
            "category": "Health",
            "schedule_type": "daily",
            "weekly_target": "",
            "user_id": second.id,
        },
    )
    assert response.status_code == 302
    sign_in(client, "First")
    client.post(
        "/habits/new",
        data={
            "name": "Private",
            "category": "Health",
            "schedule_type": "daily",
            "weekly_target": "",
            "user_id": second.id,
        },
    )
    with app.app_context():
        habit = db.session.scalar(select(Habit))
        assert habit.user_id == first.id


def test_checkin_idempotence_correction_and_undo(app, client, add_user, add_habit):
    user = add_user()
    habit = add_habit(user.id)
    sign_in(client)
    today = today_for(app)

    client.post(f"/habits/{habit.id}/check-ins")
    client.post(f"/habits/{habit.id}/check-ins")
    with app.app_context():
        assert db.session.scalar(select(func.count(CheckIn.id))) == 1

    past = today - timedelta(days=3)
    client.post(f"/habits/{habit.id}/check-ins", data={"date": past.isoformat()})
    with app.app_context():
        past_record = db.session.scalar(select(CheckIn).where(CheckIn.date == past))
        past_id = past_record.id

    corrected = today - timedelta(days=2)
    client.post(
        f"/habits/{habit.id}/check-ins",
        data={"date": corrected.isoformat(), "check_in_id": str(past_id)},
    )
    with app.app_context():
        saved = db.session.get(CheckIn, past_id)
        assert saved.date == corrected

    other_day = today - timedelta(days=1)
    client.post(f"/habits/{habit.id}/check-ins", data={"date": other_day.isoformat()})
    conflict = client.post(
        f"/habits/{habit.id}/check-ins",
        data={"date": other_day.isoformat(), "check_in_id": str(past_id)},
        follow_redirects=True,
    )
    assert b"already recorded" in conflict.data
    with app.app_context():
        assert db.session.get(CheckIn, past_id).date == corrected
        other = db.session.scalar(select(CheckIn).where(CheckIn.date == other_day))
        other_id = other.id

    client.post(f"/check-ins/{other_id}/undo")
    with app.app_context():
        assert db.session.get(CheckIn, other_id) is None


def test_invalid_and_future_checkin_dates_are_rejected(
    app, client, add_user, add_habit
):
    user = add_user()
    habit = add_habit(user.id)
    sign_in(client)
    tomorrow = today_for(app) + timedelta(days=1)
    for value in ("not-a-date", tomorrow.isoformat()):
        response = client.post(
            f"/habits/{habit.id}/check-ins",
            data={"date": value},
            follow_redirects=True,
        )
        assert b"valid date" in response.data
    with app.app_context():
        assert db.session.scalar(select(func.count(CheckIn.id))) == 0


def test_paused_habit_rejects_checkin_and_undo(
    app, client, add_user, add_habit, add_check_in
):
    user = add_user()
    habit = add_habit(user.id)
    check_in = add_check_in(habit.id, date.today())
    sign_in(client)
    client.post(f"/habits/{habit.id}/pause")
    response = client.post(f"/habits/{habit.id}/check-ins", follow_redirects=True)
    assert b"Only active habits" in response.data
    response = client.post(f"/check-ins/{check_in.id}/undo", follow_redirects=True)
    assert b"cannot be undone" in response.data
    with app.app_context():
        assert db.session.get(CheckIn, check_in.id) is not None


def test_owner_scoped_habit_and_checkin_routes_return_not_found(
    app, client, add_user, add_habit, add_check_in
):
    first = add_user(username="First")
    second = add_user(username="Second")
    foreign_habit = add_habit(second.id, name="Secret habit")
    foreign_check_in = add_check_in(foreign_habit.id, date.today())
    sign_in(client, "First")

    assert client.get(f"/habits/{foreign_habit.id}/edit").status_code == 404
    assert client.post(f"/habits/{foreign_habit.id}/pause").status_code == 404
    assert client.post(f"/check-ins/{foreign_check_in.id}/undo").status_code == 404
    with app.app_context():
        assert db.session.get(Habit, foreign_habit.id).status == "active"
        assert db.session.get(CheckIn, foreign_check_in.id) is not None
        assert db.session.get(Habit, foreign_habit.id).user_id == second.id
        assert first.id != second.id


def test_lifecycle_and_delete_cascade(app, client, add_user, add_habit, add_check_in):
    user = add_user()
    habit = add_habit(user.id)
    check_in = add_check_in(habit.id, date.today())
    sign_in(client)

    assert client.get(f"/habits/{habit.id}/delete").status_code == 200
    client.post(f"/habits/{habit.id}/pause")
    with app.app_context():
        assert db.session.get(Habit, habit.id).status == "paused"
        assert db.session.get(CheckIn, check_in.id) is not None

    client.post(f"/habits/{habit.id}/resume")
    client.post(f"/habits/{habit.id}/archive")
    client.post(f"/habits/{habit.id}/resume", follow_redirects=True)
    with app.app_context():
        assert db.session.get(Habit, habit.id).status == "archived"

    cancelled = client.post(f"/habits/{habit.id}/delete", data={"confirm": "no"})
    assert cancelled.status_code == 302
    with app.app_context():
        assert db.session.get(Habit, habit.id) is not None

    client.post(f"/habits/{habit.id}/delete", data={"confirm": "yes"})
    with app.app_context():
        assert db.session.get(Habit, habit.id) is None
        assert db.session.get(CheckIn, check_in.id) is None


def test_edit_changes_schedule_without_moving_existing_checkins(
    app, client, add_user, add_habit, add_check_in
):
    user = add_user()
    habit = add_habit(user.id)
    check_date = date(2026, 2, 4)
    check_in = add_check_in(habit.id, check_date)
    sign_in(client)

    response = client.post(
        f"/habits/{habit.id}/edit",
        data={
            "name": "Updated",
            "category": "Fitness",
            "description": "",
            "schedule_type": "weekly",
            "weekly_target": "3",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        saved = db.session.get(Habit, habit.id)
        assert saved.name == "Updated"
        assert saved.schedule_type == "weekly"
        assert saved.weekly_target == 3
        assert db.session.get(CheckIn, check_in.id).date == check_date


def test_weekly_tracker_hides_met_target_and_shows_progress(
    app, client, add_user, add_habit, add_check_in
):
    user = add_user()
    done = add_habit(
        user.id, name="Target met", schedule_type="weekly", weekly_target=2
    )
    pending = add_habit(
        user.id, name="Target pending", schedule_type="weekly", weekly_target=3
    )
    with app.app_context():
        week_start, _week_end = current_week()
    add_check_in(done.id, week_start)
    add_check_in(done.id, week_start + timedelta(days=1))
    add_check_in(pending.id, week_start)
    sign_in(client)

    response = client.get("/")
    assert response.status_code == 200
    assert b"Target met" not in response.data
    assert b"Target pending" in response.data
    assert b"1 of 3 completions this week" in response.data


def test_today_dashboard_switch_reflects_completion_and_weekly_progress(
    app, client, add_user, add_habit
):
    user = add_user()
    habit = add_habit(user.id, name="Walk", schedule_type="weekly", weekly_target=2)
    sign_in(client)

    response = client.get("/")
    assert b'role="switch" aria-checked="false"' in response.data
    assert b'value="0" max="2"' in response.data

    client.post(f"/habits/{habit.id}/check-ins")
    response = client.get("/")
    assert b'role="switch" aria-checked="true"' in response.data
    assert b'value="1" max="2"' in response.data
    assert b"1 of 2 completions this week" in response.data


def test_progress_includes_archived_history_and_no_other_user_data(
    app, client, add_user, add_habit, add_check_in
):
    first = add_user(username="First")
    second = add_user(username="Second")
    archived = add_habit(first.id, name="Archived habit", status="archived")
    foreign = add_habit(second.id, name="Other private habit")
    add_check_in(archived.id, today_for(app) - timedelta(days=1))
    add_check_in(foreign.id, today_for(app))
    sign_in(client, "First")

    response = client.get("/progress")
    assert response.status_code == 200
    assert b"Archived habit" in response.data
    assert b"Other private habit" not in response.data
    assert b"Undo this check-in" not in response.data


def test_progress_dashboard_periods_and_owned_activity_summaries(
    app, client, add_user, add_habit, add_check_in
):
    user = add_user()
    daily = add_habit(user.id, name="Read")
    weekly = add_habit(
        user.id, name="Walk", schedule_type="weekly", weekly_target=3
    )
    paused = add_habit(user.id, name="Paused", status="paused")
    archived = add_habit(user.id, name="Archived", status="archived")
    today = today_for(app)
    with app.app_context():
        week_start, _week_end = current_week(today)
    add_check_in(daily.id, today)
    add_check_in(weekly.id, week_start)
    add_check_in(paused.id, today)
    add_check_in(archived.id, today - timedelta(days=10))
    sign_in(client)

    default_period = client.get("/progress")
    assert default_period.status_code == 200
    assert b"in the last 30 days" in default_period.data
    assert b"<strong>4</strong>" in default_period.data
    assert b"<strong>2</strong>" in default_period.data
    assert b"1 <span>of 3</span>" in default_period.data
    assert b"Archived" in default_period.data
    assert default_period.data.count(b'class="consistency-cell level-') == 30

    seven_days = client.get("/progress?period=7")
    assert seven_days.status_code == 200
    assert b"in the last 7 days" in seven_days.data
    assert b"<strong>3</strong>" in seven_days.data
    assert seven_days.data.count(b'class="consistency-cell level-') == 7

    ninety_days = client.get("/progress?period=90")
    assert ninety_days.status_code == 200
    assert b"in the last 90 days" in ninety_days.data
    assert ninety_days.data.count(b'class="consistency-cell level-') == 90
    assert b"Daily completion counts for the last 90 days" in ninety_days.data


def test_progress_rejects_unsupported_and_repeated_periods(client, add_user):
    add_user()
    sign_in(client)

    assert client.get("/progress?period=14").status_code == 400
    assert client.get("/progress?period=7&period=30").status_code == 400


def test_progress_empty_activity_has_neutral_accessible_visuals(
    client, add_user, add_habit
):
    user = add_user()
    add_habit(user.id, name="Read")
    sign_in(client)

    response = client.get("/progress")

    assert response.status_code == 200
    assert b"No completions are recorded in this period." in response.data
    assert b"0 completions" in response.data
    assert response.data.count(b'class="consistency-cell level-0"') == 30
    assert b"Weekly goal progress" not in response.data


def test_progress_shows_weekly_target_milestone(
    client, add_user, add_habit, add_check_in
):
    user = add_user()
    habit = add_habit(
        user.id, name="Walk", schedule_type="weekly", weekly_target=1
    )
    add_check_in(habit.id, today_for(client.application))
    sign_in(client)

    response = client.get("/progress")

    assert b"You met all your active weekly targets this week." in response.data


def test_management_page_exposes_paused_habit_resume_action(
    client, add_user, add_habit
):
    user = add_user()
    habit = add_habit(user.id, status="paused")
    sign_in(client)
    response = client.get("/habits/manage")
    assert b"Paused" in response.data
    assert f"/habits/{habit.id}/resume".encode() in response.data


def test_calendar_helpers_use_monday_week_and_strict_dates(app):
    with app.app_context():
        today = current_date()
        start, end = current_week(today)
        assert start.weekday() == 0
        assert end.weekday() == 6
        assert (end - start).days == 6
        assert parse_iso_date("2026-02-28") == date(2026, 2, 28)
        assert parse_iso_date("2026-2-8") is None
        assert parse_iso_date("not-a-date") is None


def test_configured_timezone_defines_current_date(app, monkeypatch):
    from datetime import datetime

    import hitchstep.habits.scheduling as scheduling

    class FixedClock:
        @staticmethod
        def now(tz=None):
            utc_value = datetime(2026, 1, 1, 7, 30, tzinfo=UTC)
            return utc_value.astimezone(tz)

    app.config["APP_TIMEZONE"] = "America/Los_Angeles"
    monkeypatch.setattr(scheduling, "datetime", FixedClock)
    with app.app_context():
        assert current_date() == date(2025, 12, 31)
