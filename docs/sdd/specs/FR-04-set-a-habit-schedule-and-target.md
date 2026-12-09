# FR-04 - Set a habit schedule and target

| Field | Value |
|---|---|
| Type | Functional specification |
| Status | Approved for implementation |
| Implements | [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md) |
| Related requirements | [FR-02](../requirements/FR-02-create-a-habit.md), [FR-03](../requirements/FR-03-manage-a-habit-lifecycle.md), [FR-05](../requirements/FR-05-record-and-correct-check-ins.md), [FR-06](../requirements/FR-06-view-habits-due-today.md), [FR-07](../requirements/FR-07-review-progress.md), [FR-08](../requirements/FR-08-provide-validation-and-feedback.md), [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md), [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | MVP daily and weekly-target schedule persistence and calendar calculations |

## 1. Purpose

Define how the application validates, persists, and evaluates daily schedules
and weekly completion targets. This specification establishes one
Monday-through-Sunday week boundary and one date-based check-in rule for
today, due-today, weekly progress, and history views.

## 2. Schedule fields

The habit schedule has two fields:

- `schedule_type`: one of `daily` or `weekly`.
- `weekly_target`: nullable for `daily`; a whole number from 1 through 7 for
  `weekly`.

The schedule is selected on habit creation and may be changed through the
edit flow defined by FR-03.

| Schedule | Stored value | Target | Intended behavior |
|---|---|---:|---|
| Daily | `daily` | `NULL` | Active habit is due on each calendar date |
| Weekly target | `weekly` | 1 through 7 | Active habit remains relevant until the target is met in the current Monday-Sunday week |

The form must require an explicit schedule choice. It must not default either
option on behalf of the user.

## 3. Validation

Validate schedule fields on the server for both create and edit submissions.
Flask-WTF form validation and server-side domain validation are mandatory;
client-side behavior may provide hints but cannot replace server validation.

- Reject a missing or unsupported `schedule_type`.
- Reject `weekly_target` for a missing, decimal, signed-fractional, or
  otherwise invalid integer value.
- Reject a weekly target below 1 or above 7.
- Reject a weekly target supplied for `daily`.
- For `daily`, clear or ignore any submitted weekly target and persist
  `weekly_target=NULL`.
- For `weekly`, persist the validated integer target and a `weekly` schedule
  type.
- Field errors identify the schedule or target and explain how to correct it.
- Invalid schedule input must not alter an existing habit or create a new
  record.
- Database constraints should enforce the supported schedule values and the
  1-through-7 weekly range where reliable in SQLite.

## 4. Daily behavior

- An active daily habit is due on every calendar date while active.
- Paused and archived habits are not due.
- One check-in may exist for the habit and a calendar date.
- A daily habit completed today is shown as complete in today's view.
- Daily habit history displays completion status by date rather than applying
  a completion target to missed dates.
- A completion on a past date counts in the corresponding daily history period
  and is not moved or reclassified.

## 5. Weekly-target behavior

- A weekly-target habit has a target of 1 through 7 completions.
- Count distinct check-in dates within the habit owner's configured local
  calendar date range.
- Completion count is the number of unique check-in dates in the Monday through
  Sunday week. Multiple submitted attempts for the same habit and date count
  only once.
- An active weekly-target habit remains in today's due list until its
  current-week count reaches its current target.
- On the Monday when a new week begins, the count restarts at zero for that
  week's progress.
- Once met, the weekly-target habit is omitted from the due-today list for
  the remainder of that week, even if today differs from the target date.
- The application does not infer, select, or require specific weekdays.

## 6. Calendar date rule

Use one consistent calendar-date and timezone rule for schedule evaluation,
check-ins, due-today display, and progress calculations:

- Store check-in dates as a calendar date, not a timestamp.
- Determine the user's current calendar date in the application's configured
  timezone.
- Use the application's configured timezone consistently instead of mixing
  server UTC and browser local dates.
- The current week begins on Monday at 00:00 in that timezone and ends on
  Sunday at the end of that calendar date.
- The implementation must define and test the configured timezone behavior,
  even if it defaults to UTC in development.
- Server-submitted future dates remain subject to the rejection rules in
  FR-05.

The exact timezone configuration may be deployment-specific, but it must not
allow one flow to use a different date or week boundary than another flow.

## 7. Schedule changes

Schedule changes apply to active tracking going forward and do not alter
existing check-in records.

- Changing a daily habit to `weekly` requires a valid target and persists
  the target before future due/progress calculations use the new schedule.
- Changing a weekly habit to `daily` clears `weekly_target` and removes the
  target from the daily representation.
- Changing the target of an existing weekly habit updates the target used for
  future due-today and progress calculations.
- Editing schedule fields does not create, move, delete, or duplicate
  check-ins.
- Existing check-in dates remain unchanged and continue to belong to the
  Monday-Sunday week containing that date.
- Schedule changes do not backfill schedule history in the MVP. Completed
  check-ins in historical periods remain real completion events, while the
  current habit schedule and target determine active/current-week
  calculations.
- Historical views must show whether each represented date is complete or
  incomplete without retroactively deleting, merging, or changing check-ins.

## 8. Persistence and queries

On a successful create or edit transaction, persist the schedule and target
atomically with the habit's other fields.

The `Habit` SQLAlchemy model stores, at minimum:

- Stable habit identifier.
- Owner account identifier.
- `schedule_type`.
- Nullable `weekly_target`.
- Lifecycle status.

Queries used for active scheduling must include:

- The authenticated owner's account identifier.
- Lifecycle status equal to `active`.
- The relevant schedule field and current week period.

For a weekly count, select distinct check-in calendar dates for the owned
habit whose dates fall within the current Monday-Sunday period. Do not sum
multiple rows or trust check-in notes or timestamps.

Use a unique constraint on `(habit_id, date)` for check-ins or equivalent
database and application logic so duplicate completion attempts cannot create
multiple completions for one date.

## 9. Failure and feedback behavior

- Missing or invalid schedule fields prevent habit creation or editing and
  produce visible field-level feedback.
- A valid schedule write completes and only then produces success feedback.
- A database failure rolls back the schedule change and does not present a
  success confirmation.
- If schedule calculation encounters invalid persisted data, it must fail
  safely and show a non-success recovery message rather than treating the
  habit as a valid schedule.
- Schedule or target errors must not expose another user's data or SQL details.

## 10. Verification cases

Run these checks with pytest and the Flask test client using an isolated test
SQLite database.

1. Create and edit each schedule type and verify `daily` stores a null target
   while `weekly` stores an integer target.
2. Submit a missing schedule, unsupported schedule, missing target, target
   0, target 8, and fractional or malformed targets; verify no schedule is
   saved and field feedback is shown.
3. Create weekly targets at 1 and 7 and verify both values persist and display.
4. Change a daily habit to weekly and verify the target is required and saved.
5. Change a weekly habit to daily and verify `weekly_target` becomes null.
6. Change a weekly target and verify existing check-in dates remain unchanged.
7. Verify all dates from Monday through Sunday belong to the same weekly period
   and dates on adjacent weeks do not contribute to it.
8. Submit the second completion attempt for the same habit and date and verify
   the weekly count remains unchanged.
9. Verify a weekly target 3 habit appears due until 3 distinct current-week
   dates are complete, then is omitted for the rest of that week.
10. Verify a paused or archived habit is not shown as due even though its
    schedule is valid.
11. Verify progress for one account does not include another account's
    check-ins.
12. Verify a timezone date near UTC day boundaries resolves to the configured
    application date and Monday-Sunday week consistently across all views.
13. Simulate a database failure during schedule persistence and verify rollback
    and no success-shaped response.

## 11. Out of scope

Selected weekdays, custom rolling windows, multiple completions per date,
partial completions, times of day, reminders, streak scores, and historical
schedule snapshots.
