# FR-05 — Record and correct check-ins design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [FR-05](../specs/FR-05-record-and-correct-check-ins.md) |
| Requirement | [FR-05](../requirements/FR-05-record-and-correct-check-ins.md) |
| Related designs | [FR-01](./FR-01-account-access-and-data-isolation.md), [FR-04](./FR-04-set-a-habit-schedule-and-target.md), [FR-06](./FR-06-view-habits-due-today.md), [FR-07](./FR-07-review-progress.md) |

## 1. Design goal

Implement idempotent, owner-scoped check-in create, correction, and undo
flows, with a unique completion per habit and calendar date.

## 2. Data and route design

`CheckIn` stores a stable ID, non-null `habit_id`, calendar `date`, and
creation timestamp. Add a unique constraint on `(habit_id, date)` and a
foreign key/cascade policy consistent with FR-03.

Use authenticated POST routes:

- `POST /habits/<habit_id>/check-ins` to complete today or backfill/update a
  valid date.
- `POST /check-ins/<check_in_id>/undo` to undo an owned completion.

All forms include CSRF. Resolve habits and check-ins through the owner
relationship, never a submitted user ID. Return not-found for missing or
foreign records.

## 3. Write rules

For create/backfill: resolve an owned active habit, parse a calendar date,
reject malformed/future dates, then insert within a transaction. Today is
derived from the configured application timezone, not the browser.

An existing `(habit, date)` completion is idempotent: do not add another row
or change the original creation timestamp. Backfill has no fixed lookback
limit.

For correction: require an owned check-in under an active habit; validate a
past/current target date; update the existing row. If another row already
uses the target date, leave both unchanged and show actionable feedback.

Undo deletes only an owned check-in whose parent habit is active. Reject
undo for paused or archived habits. Commit before success feedback. Every
failed write rolls back.

## 4. UI and feedback

Use ordinary Jinja forms for complete, correct-date, and undo actions. The
core flow works without JavaScript. Show completion state and errors as text
as well as styling. Duplicate attempts may return a no-change message, never
a double-count success.

## 5. Verification

Test today, arbitrary past dates, malformed/future dates, duplicate
submission, correction success and collision, undo, inactive habits,
ownership denial, CSRF, configured timezone boundaries, and transaction
failures. Assert stored row count/date and recalculated progress.

## 6. Implementation tasks

1. Add CheckIn model, foreign key, uniqueness constraint, and migration.
2. Implement date parsing and configured-timezone helper integration.
3. Implement owner-scoped create/backfill/correction and undo services/routes.
4. Add accessible action forms and committed-state feedback.
5. Add idempotency, collision, ownership, and rollback tests.

## 7. Out of scope

Partial completion, notes, attachments, multiple completions per date,
streaks, imports, and inactive/deleted-habit check-ins.
