from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest
from sqlalchemy import func, select

from getbetter.extensions import db
from getbetter.habits.scheduling import current_date
from getbetter.models import (
    CheckIn,
    Habit,
    PersonalReward,
    PersonalRewardTarget,
)


def sign_in(client, username="TestUser"):
    response = client.post(
        "/login",
        data={"username": username, "password": "correct horse battery"},
    )
    assert response.status_code == 302


def today_for(app) -> date:
    with app.app_context():
        return current_date()


def reward_form_data(
    habit_id: int,
    *,
    start_date: date,
    end_date: date,
    required_days: int = 1,
    success_mode: str = "all",
    required_target_count: str = "",
    description: str = "A new watch",
):
    return {
        "description": description,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "success_mode": success_mode,
        "required_target_count": required_target_count,
        "targets-0-habit_id": str(habit_id),
        "targets-0-required_days": str(required_days),
    }


def add_second_target(data, habit_id: int, required_days: int):
    data.update(
        {
            "targets-1-habit_id": str(habit_id),
            "targets-1-required_days": str(required_days),
        }
    )
    return data


def test_create_reward_persists_owner_scoped_targets(
    app, client, add_user, add_habit
):
    user = add_user()
    habit = add_habit(user.id, name="Exercise")
    other_user = add_user(username="Other")
    foreign_habit = add_habit(other_user.id, name="Private habit")
    today = today_for(app)
    sign_in(client)

    response = client.post(
        "/rewards/new",
        data=reward_form_data(
            habit.id,
            start_date=today,
            end_date=today + timedelta(days=29),
            required_days=20,
        ),
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Reward created." in response.data
    assert b"A new watch" in response.data
    with app.app_context():
        reward = db.session.scalar(select(PersonalReward))
        target = db.session.scalar(select(PersonalRewardTarget))
        assert reward.user_id == user.id
        assert reward.required_target_count == 1
        assert reward.success_mode == "all"
        assert target.habit_id == habit.id
        assert target.habit_name_snapshot == "Exercise"
        assert target.required_days == 20

    foreign_data = reward_form_data(
        foreign_habit.id,
        start_date=today,
        end_date=today + timedelta(days=29),
    )
    response = client.post("/rewards/new", data=foreign_data)
    assert b"Choose one of your habits." in response.data
    with app.app_context():
        assert db.session.scalar(select(func.count(PersonalReward.id))) == 1


@pytest.mark.parametrize(
    (
        "start_offset",
        "end_offset",
        "required_days",
        "success_mode",
        "required",
        "error",
    ),
    [
        (-1, 0, 1, "all", "", b"today or later"),
        (0, -1, 1, "all", "", b"on or after"),
        (0, 1, 3, "all", "", b"2-day reward period"),
        (0, 1, 1, "minimum", "2", b"Choose a number from 1 to 1"),
    ],
)
def test_invalid_reward_rules_do_not_persist(
    app,
    client,
    add_user,
    add_habit,
    start_offset,
    end_offset,
    required_days,
    success_mode,
    required,
    error,
):
    user = add_user()
    habit = add_habit(user.id)
    today = today_for(app)
    sign_in(client)
    response = client.post(
        "/rewards/new",
        data=reward_form_data(
            habit.id,
            start_date=today + timedelta(days=start_offset),
            end_date=today + timedelta(days=end_offset),
            required_days=required_days,
            success_mode=success_mode,
            required_target_count=required,
        ),
    )
    assert response.status_code == 200
    assert error in response.data
    with app.app_context():
        assert db.session.scalar(select(func.count(PersonalReward.id))) == 0


def test_reward_progress_and_homepage_are_owner_scoped(
    app, client, add_user, add_habit, add_check_in
):
    user = add_user()
    first = add_habit(user.id, name="Exercise")
    second = add_habit(user.id, name="Protein")
    other_user = add_user(username="Other")
    foreign_habit = add_habit(other_user.id, name="Private")
    today = today_for(app)
    sign_in(client)
    data = reward_form_data(
        first.id,
        start_date=today,
        end_date=today + timedelta(days=9),
        required_days=2,
        success_mode="minimum",
        required_target_count="1",
    )
    add_second_target(data, second.id, 3)
    client.post("/rewards/new", data=data)
    add_check_in(first.id, today)
    add_check_in(second.id, today)
    add_check_in(foreign_habit.id, today)

    response = client.get("/")
    assert response.status_code == 200
    assert b"Personal rewards" in response.data
    assert b"Exercise" in response.data
    assert b"Private" not in response.data
    assert b"1 / 2 days" in response.data
    assert b"1 / 3 days" in response.data

    response = client.get("/rewards")
    assert response.status_code == 200
    assert b"Private" not in response.data


def test_homepage_and_reward_pages_have_useful_empty_states(client, add_user):
    add_user()
    sign_in(client)
    assert b"No personal rewards yet" in client.get("/rewards").data
    response = client.get("/")
    assert response.status_code == 200
    assert b"Personal rewards" not in response.data


def test_add_target_action_preserves_form_values(client, add_user, add_habit):
    user = add_user()
    first = add_habit(user.id, name="Exercise")
    add_habit(user.id, name="Protein")
    sign_in(client)
    response = client.post(
        "/rewards/new",
        data={
            "description": "A trip",
            "start_date": today_for(client.application).isoformat(),
            "end_date": (
                today_for(client.application) + timedelta(days=20)
            ).isoformat(),
            "success_mode": "all",
            "targets-0-habit_id": str(first.id),
            "targets-0-required_days": "10",
            "action": "add_target",
        },
    )
    assert response.status_code == 200
    assert b'value="A trip"' in response.data
    assert b'name="targets-1-habit_id"' in response.data
    assert b'value="10"' in response.data


def test_met_reward_requires_explicit_review_and_freezes_snapshot(
    app, client, add_user, add_habit, add_check_in, monkeypatch
):
    user = add_user()
    habit = add_habit(user.id, name="Exercise")
    today = today_for(app)
    sign_in(client)
    response = client.post(
        "/rewards/new",
        data=reward_form_data(
            habit.id,
            start_date=today,
            end_date=today,
            required_days=1,
        ),
    )
    assert response.status_code == 302
    with app.app_context():
        reward = db.session.scalar(select(PersonalReward))
        reward_id = reward.id
    check_in = add_check_in(habit.id, today)

    assert client.get(f"/rewards/{reward_id}").status_code == 200
    with app.app_context():
        assert db.session.get(PersonalReward, reward_id).resolved_at is None

    tomorrow = today + timedelta(days=1)
    monkeypatch.setattr("getbetter.rewards.routes.current_date", lambda: tomorrow)
    response = client.post(f"/rewards/{reward_id}/resolve", follow_redirects=True)
    assert response.status_code == 200
    assert b"Earned" in response.data
    with app.app_context():
        reward = db.session.get(PersonalReward, reward_id)
        target = db.session.scalar(
            select(PersonalRewardTarget).where(
                PersonalRewardTarget.reward_id == reward_id
            )
        )
        target_id = target.id
        assert reward.outcome == "earned"
        assert reward.resolved_at is not None
        assert reward.finalized_at is not None
        assert target.completed_days_at_resolution == 1
        check_in = db.session.scalar(
            select(CheckIn).where(CheckIn.habit_id == habit.id)
        )
        check_in.date = tomorrow
        db.session.commit()

    response = client.get(f"/rewards/{reward_id}")
    assert b"1 of 1 days" in response.data
    with app.app_context():
        target = db.session.get(PersonalRewardTarget, target_id)
        assert target.completed_days_at_resolution == 1


@pytest.mark.parametrize(
    ("outcome", "label"),
    [("consolation", b"Consolation"), ("not_obtained", b"Not obtained")],
)
def test_missed_reward_can_defer_and_choose_outcome(
    app, client, add_user, add_habit, add_check_in, monkeypatch, outcome, label
):
    user = add_user()
    habit = add_habit(user.id, name="Read")
    today = today_for(app)
    sign_in(client)
    client.post(
        "/rewards/new",
        data=reward_form_data(
            habit.id,
            start_date=today,
            end_date=today + timedelta(days=1),
            required_days=2,
        ),
    )
    with app.app_context():
        reward = db.session.scalar(select(PersonalReward))
        reward_id = reward.id
    check_in = add_check_in(habit.id, today)
    tomorrow = today + timedelta(days=2)
    monkeypatch.setattr("getbetter.rewards.routes.current_date", lambda: tomorrow)

    response = client.post(f"/rewards/{reward_id}/resolve", follow_redirects=True)
    assert response.status_code == 200
    assert b"Your progress is ready to review." in response.data
    assert b"1 of 2 days" in response.data
    assert b"at least 90%" not in response.data
    with app.app_context():
        reward = db.session.get(PersonalReward, reward_id)
        target = db.session.scalar(
            select(PersonalRewardTarget).where(
                PersonalRewardTarget.reward_id == reward_id
            )
        )
        assert reward.outcome == "awaiting_decision"
        assert reward.resolved_at is not None
        assert reward.finalized_at is None
        assert target.completed_days_at_resolution == 1

    with app.app_context():
        saved_check_in = db.session.get(CheckIn, check_in.id)
        saved_check_in.date = tomorrow
        db.session.commit()
    response = client.get(f"/rewards/{reward_id}")
    assert b"1 of 2 days" in response.data

    response = client.post(
        f"/rewards/{reward_id}/outcome",
        data={"outcome": outcome},
        follow_redirects=True,
    )
    assert label in response.data
    with app.app_context():
        reward = db.session.get(PersonalReward, reward_id)
        assert reward.outcome == outcome
        assert reward.finalized_at is not None


def test_threshold_suggestion_and_outcome_values(
    app, client, add_user, add_habit, monkeypatch
):
    user = add_user()
    first = add_habit(user.id, name="Exercise")
    second = add_habit(user.id, name="Protein")
    today = today_for(app)
    sign_in(client)
    data = reward_form_data(
        first.id,
        start_date=today,
        end_date=today + timedelta(days=9),
        required_days=10,
        success_mode="minimum",
        required_target_count="2",
    )
    add_second_target(data, second.id, 10)
    client.post("/rewards/new", data=data)
    with app.app_context():
        reward = db.session.scalar(select(PersonalReward))
        reward_id = reward.id
        targets = db.session.scalars(
            select(PersonalRewardTarget).where(
                PersonalRewardTarget.reward_id == reward_id
            )
        ).all()
        targets[0].completed_days_at_resolution = 9
        targets[1].completed_days_at_resolution = 9
        reward.resolved_at = datetime.now(UTC)
        reward.outcome = "awaiting_decision"
        db.session.commit()

    response = client.get(f"/rewards/{reward_id}")
    assert b"at least 90% average progress" in response.data
    invalid = client.post(
        f"/rewards/{reward_id}/outcome",
        data={"outcome": "earned"},
        follow_redirects=True,
    )
    assert b"Choose an available outcome" in invalid.data
    with app.app_context():
        assert db.session.get(PersonalReward, reward_id).outcome == "awaiting_decision"


def test_upcoming_target_removal_and_active_target_lock(
    app, client, add_user, add_habit, monkeypatch
):
    user = add_user()
    first = add_habit(user.id, name="Exercise")
    second = add_habit(user.id, name="Protein")
    today = today_for(app)
    sign_in(client)
    data = reward_form_data(
        first.id,
        start_date=today + timedelta(days=1),
        end_date=today + timedelta(days=10),
        success_mode="minimum",
        required_target_count="2",
    )
    add_second_target(data, second.id, 4)
    client.post("/rewards/new", data=data)
    with app.app_context():
        reward = db.session.scalar(select(PersonalReward))
        reward_id = reward.id
        first_target = db.session.scalar(
            select(PersonalRewardTarget).where(
                PersonalRewardTarget.habit_id == first.id
            )
        )
        first_target_id = first_target.id

    response = client.post(
        f"/rewards/{reward_id}/targets/{first_target_id}/remove",
        data={"required_target_count": "1"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Target removed" in response.data
    with app.app_context():
        reward = db.session.get(PersonalReward, reward_id)
        assert reward.required_target_count == 1
        assert len(reward.targets) == 1

    monkeypatch.setattr(
        "getbetter.rewards.routes.current_date", lambda: today + timedelta(days=2)
    )
    with app.app_context():
        remaining = db.session.scalar(
            select(PersonalRewardTarget).where(
                PersonalRewardTarget.reward_id == reward_id
            )
        )
        remaining_id = remaining.id
    response = client.post(
        f"/rewards/{reward_id}/targets/{remaining_id}/remove",
        data={"required_target_count": "1"},
        follow_redirects=True,
    )
    assert b"Targets are locked" in response.data
    with app.app_context():
        assert len(db.session.get(PersonalReward, reward_id).targets) == 1


def test_linked_habit_cannot_be_deleted_until_final_target_unlink(
    app, client, add_user, add_habit, monkeypatch
):
    user = add_user()
    habit = add_habit(user.id, name="Read")
    today = today_for(app)
    sign_in(client)
    client.post(
        "/rewards/new",
        data=reward_form_data(
            habit.id,
            start_date=today,
            end_date=today,
            required_days=1,
        ),
    )
    with app.app_context():
        reward = db.session.scalar(select(PersonalReward))
        reward_id = reward.id
        target = db.session.scalar(
            select(PersonalRewardTarget).where(
                PersonalRewardTarget.reward_id == reward_id
            )
        )
        target_id = target.id

    blocked = client.get(f"/habits/{habit.id}/delete")
    assert b"cannot be deleted" in blocked.data
    denied = client.post(
        f"/habits/{habit.id}/delete",
        data={"confirm": "yes"},
        follow_redirects=True,
    )
    assert b"Remove this habit from every reward" in denied.data
    with app.app_context():
        assert db.session.get(Habit, habit.id) is not None

    with app.app_context():
        reward = db.session.get(PersonalReward, reward_id)
        target = db.session.get(PersonalRewardTarget, target_id)
        reward.outcome = "earned"
        reward.resolved_at = datetime.now(UTC)
        reward.finalized_at = datetime.now(UTC)
        target.completed_days_at_resolution = 1
        db.session.commit()

    unlink = client.post(
        f"/rewards/{reward_id}/targets/{target_id}/remove",
        follow_redirects=True,
    )
    assert b"Habit unlinked" in unlink.data
    with app.app_context():
        target = db.session.get(PersonalRewardTarget, target_id)
        assert target.habit_id is None
        assert target.habit_name_snapshot == "Read"
        assert target.completed_days_at_resolution == 1
        assert db.session.get(PersonalReward, reward_id).outcome == "earned"

    deleted = client.post(
        f"/habits/{habit.id}/delete",
        data={"confirm": "yes"},
        follow_redirects=True,
    )
    assert b"Habit and its check-ins were deleted." in deleted.data
    with app.app_context():
        assert db.session.get(Habit, habit.id) is None
        assert db.session.get(PersonalRewardTarget, target_id).habit_id is None


def test_foreign_reward_is_not_found(app, client, add_user, add_habit):
    owner = add_user(username="Owner")
    habit = add_habit(owner.id)
    today = today_for(app)
    client.post(
        "/login",
        data={"username": "Owner", "password": "correct horse battery"},
    )
    client.post(
        "/rewards/new",
        data=reward_form_data(habit.id, start_date=today, end_date=today),
    )
    with app.app_context():
        reward_id = db.session.scalar(select(PersonalReward.id))
    add_user(username="Other")
    client.post(
        "/logout",
        data={"csrf_token": ""},
    )
    sign_in(client, "Other")
    assert client.get(f"/rewards/{reward_id}").status_code == 404


def test_reward_post_requires_csrf(app, client, add_user):
    add_user()
    sign_in(client)
    app.config["WTF_CSRF_ENABLED"] = True
    response = client.post("/rewards/new", data={"description": "Missing token"})
    assert response.status_code == 400
