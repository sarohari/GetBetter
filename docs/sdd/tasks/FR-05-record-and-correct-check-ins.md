# Task — Implement check-in recording and correction

| Field | Value |
|---|---|
| Type | Functional implementation task |
| Status | Ready |
| Design | [FR-05 design](../design/FR-05-record-and-correct-check-ins.md) |
| Specification | [FR-05](../specs/FR-05-record-and-correct-check-ins.md) |
| Requirement | [FR-05](../requirements/FR-05-record-and-correct-check-ins.md) |

## Objective

Implement owner-authorized check-in create/backfill/correction/undo flows with
one completion per habit per calendar date.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- [FR-01 account access](./FR-01-account-access-and-data-isolation.md)
- Habit and schedule rules from [FR-02](./FR-02-create-a-habit.md) and
  [FR-04](./FR-04-set-a-habit-schedule-and-target.md)

## Work items

- [ ] Add CheckIn model, date column, habit foreign key, and unique
  `(habit_id, date)` constraint with migration.
- [ ] Implement owner-scoped check-in create/backfill route and validation.
- [ ] Derive today from the shared configured timezone; reject malformed and
  future dates; allow valid past dates without a lookback cap.
- [ ] Make repeated same-date submissions idempotent and preserve original
  creation timestamp.
- [ ] Implement date correction by updating the existing row; reject
  collisions without changing either record.
- [ ] Implement POST/CSRF undo for an owned check-in under an active habit.
- [ ] Commit once; roll back on storage errors; report no-change distinctly
  from successful mutation where applicable.

## Acceptance criteria

1. A valid active habit accepts one completion per date.
2. Duplicate attempts do not create rows or double-count progress.
3. Past dates can be backfilled; malformed/future dates are rejected.
4. Correction updates the same row and cannot collide with another date row.
5. Undo is allowed only for active owned habits.
6. Foreign/signed-out access and invalid CSRF make no change.
7. All success feedback follows commit; failed writes roll back.

## Verification

Test create, backfill, duplicate, correction, collision, undo, inactive
states, ownership, CSRF, timezone boundaries, and simulated insert/update/
delete failures.

## Out of scope

Partial completion, notes, attachments, multiple completions per day,
streaks, imports, and inactive-habit check-ins.
