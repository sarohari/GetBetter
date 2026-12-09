# FR-04 — Set a habit schedule and target design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [FR-04](../specs/FR-04-set-a-habit-schedule-and-target.md) |
| Requirement | [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md) |
| Related designs | [FR-02](./FR-02-create-a-habit.md), [FR-03](./FR-03-manage-a-habit-lifecycle.md), [FR-05](./FR-05-record-and-correct-check-ins.md), [FR-06](./FR-06-view-habits-due-today.md), [FR-07](./FR-07-review-progress.md) |

## 1. Design goal

Implement a single schedule representation and shared calendar calculation
used consistently by habit forms, check-ins, due-today, and progress.

## 2. Schedule model and validation

Persist `schedule_type` as `daily` or `weekly` and `weekly_target` as null
for daily schedules or an integer from 1 through 7 for weekly schedules.
Require explicit choice on create and edit.

Create shared validation/domain helpers for schedule coercion and checking.
Reject missing/unknown types, malformed or fractional targets, out-of-range
targets, and targets submitted for daily schedules. Validate on the server
regardless of browser controls. Add SQLite-compatible check constraints where
reliably supported.

## 3. Calendar rules

Provide one application date/timezone helper, configured for deployment and
explicitly set in tests. Store a check-in as a calendar `DATE`, not a
timestamp. Calculate the current period as Monday 00:00 through Sunday in
that timezone. All check-in, due-today, and progress code must call the same
helper; do not rely on browser dates.

Weekly progress counts distinct check-in dates within the current week.
Database uniqueness on `(habit_id, date)` prevents double counting. A weekly
habit remains due until the target is met, then is omitted for the remainder
of the week. Daily habits are due on each date while active.

## 4. Schedule edits

Persist schedule and target in the same transaction as the habit edit.
Changing daily to weekly requires a target; weekly to daily clears the target.
Target changes affect future/current calculations but do not move, erase, or
rewrite check-in dates. Do not invent historical schedule snapshots.

## 5. Verification

Test all valid and invalid schedule combinations; daily null-target storage;
weekly targets 1 and 7; edit transitions; duplicate-date uniqueness;
Monday/Sunday boundaries; UTC-boundary timezone behavior; target met/not met
due inclusion; inactive lifecycle exclusion; and database rollback.

## 6. Implementation tasks

1. Define and test the timezone/current-date/week-period utility.
2. Add schedule columns and database constraints via migration.
3. Implement shared server-side schedule validation.
4. Integrate with create/edit forms.
5. Integrate weekly distinct-date queries with due-today and progress.
6. Add boundary, transition, and persistence tests.

## 7. Out of scope

Selected weekdays, rolling periods, times of day, multiple completions per
date, reminders, streak scoring, and historical schedule snapshots.
