# Task — Implement schedule and calendar rules

| Field | Value |
|---|---|
| Type | Domain implementation task |
| Status | Ready |
| Design | [FR-04 design](../design/FR-04-set-a-habit-schedule-and-target.md) |
| Specification | [FR-04](../specs/FR-04-set-a-habit-schedule-and-target.md) |
| Requirement | [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md) |

## Objective

Implement shared schedule validation and one configured calendar/timezone
calculation used by create/edit, check-ins, due-today, and progress.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- [FR-01 account access](./FR-01-account-access-and-data-isolation.md)
- Habit schema from [FR-02](./FR-02-create-a-habit.md)

## Work items

- [ ] Add `schedule_type` and nullable `weekly_target` constraints/migration.
- [ ] Implement shared validation for daily/null and weekly/integer 1–7;
  reject missing, unsupported, fractional, malformed, or inapplicable values.
- [ ] Configure one application timezone and implement current-date and
  Monday–Sunday period helpers.
- [ ] Ensure check-in dates use calendar-date storage, not timestamp-derived
  browser dates.
- [ ] Integrate shared validation into create/edit forms.
- [ ] Provide reusable distinct-current-week-date count query/helper for
  schedule consumers.
- [ ] Ensure schedule edits do not mutate historical check-in dates.

## Acceptance criteria

1. Daily schedules always persist null target; weekly targets persist only
   integers 1–7.
2. Server validation rejects every invalid schedule combination without
   creating/updating a record.
3. All consumers use one configured date/timezone and Monday-start week.
4. Duplicate dates cannot inflate weekly completion counts.
5. Changing schedule/target leaves existing check-in dates unchanged.
6. Database failures roll back schedule writes and do not show success.

## Verification

Test schedule boundaries and malformed values, edit transitions, Monday and
Sunday edges, adjacent weeks, configured timezone near UTC midnight, duplicate
dates, and isolated database persistence.

## Out of scope

Selected weekdays, rolling periods, times, reminders, streak scores, and
historical schedule snapshots.
