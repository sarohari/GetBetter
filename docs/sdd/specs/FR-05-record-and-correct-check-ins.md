# FR-05 - Record and correct check-ins

| Field | Value |
|---|---|
| Type | Functional specification |
| Status | Approved for implementation |
| Implements | [FR-05](../requirements/FR-05-record-and-correct-check-ins.md) |
| Related requirements | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md), [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md), [FR-06](../requirements/FR-06-view-habits-due-today.md), [FR-07](../requirements/FR-07-review-progress.md), [FR-08](../requirements/FR-08-provide-validation-and-feedback.md), [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md), [NFR-03](../requirements/NFR-03-protect-personal-data.md), [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | MVP check-in creation, undo, backfill, date correction, ownership, and deduplication |

## 1. Purpose

Define Flask request flows and SQLAlchemy persistence for recording one
completion for an owned active habit on one calendar date. The specification
also defines undo and correction behavior, including deduplication and
ownership enforcement.

## 2. Entry and access

- Protect all check-in views and state-changing requests with Flask-Login.
- Signed-out requests redirect to sign-in and must not read or change private
  check-in data.
- Resolve the habit and check-in through queries constrained by the
  authenticated user's ownership. Never accept a user ID or owner ID from a
  form as authorization.
- For record-specific requests, return the application's standard not-found
  response for a nonexistent record or another user's check-in or habit.
- Render core tracking controls with Jinja and ordinary HTML forms. Check-ins
  and undo must work without JavaScript.
- Protect every state-changing POST request with Flask-WTF CSRF validation.

## 3. Check-in model and routes

The `CheckIn` model stores, at minimum:

- Stable check-in identifier.
- Associated habit identifier.
- Calendar date.
- Creation timestamp.

The relationship or explicit delete logic must preserve referential integrity
and ensure deleting a habit removes all associated check-ins.

Use a unique constraint on `(habit_id, date)` or equivalent database and
transaction logic. Each habit may have at most one completion for each
calendar date.

| Operation | Route | Method | Result |
|---|---|---|---|
| Record today | `/habits/<habit_id>/check-ins` | `POST` | Create completion for the configured current date |
| Backfill or correct | `/habits/<habit_id>/check-ins` | `POST` | Create or move a completion for a submitted past date |
| Undo | `/check-ins/<check_in_id>/undo` | `POST` | Delete an owned check-in |

The route names are implementation conventions. The behavior, methods,
ownership checks, date rules, and uniqueness requirements are normative.

## 4. Create and backfill

The create request may identify a target date. Omit or leave the date absent
for the normal today's-view action; explicitly submit a date for backfill or
correction.

The server determines the configured application calendar date and timezone
for a request. It must not accept a browser date as the source of today's
date.

For a create or backfill request:

1. Resolve the habit by ID and `current_user.id`.
2. Reject the request if the habit is missing, paused, archived, or deleted.
3. Parse the submitted date as a calendar date, rejecting malformed values.
4. Reject future dates.
5. Begin an atomic database operation.
6. Insert or retain one check-in for `(habit_id, date)`.
7. Commit before reporting success.

Past dates have no fixed lookback limit. The MVP permits backfill for any
valid past calendar date.

The normal today action records completion on the configured current date.
Backfill may use a date in the past that is no later than today.

## 5. Duplicate and correction behavior

- A second completion attempt for the same habit and date is idempotent:
  it may report that the habit is already complete for that date and must not
  create a second row or increase progress twice.
- A duplicate attempt must not alter an existing check-in or its creation
  timestamp.
- To correct a recorded completion's date, the user submits the check-in or
  habit action with a new valid past or current date.
- Before moving a date, verify that the check-in belongs to an owned active
  habit.
- Moving the date must update the existing row rather than delete and recreate
  it. It must not create a duplicate completion for the target date.
- If the target date already has a check-in for the same habit, reject the
  correction with actionable feedback and leave both existing rows unchanged.
- A correction to the same date leaves the check-in unchanged and may return
  a non-destructive already-complete message.
- Editing or archiving a habit does not itself move or create check-ins.

## 6. Undo

- Undo removes the owned check-in and is available from the tracking or
  history interface.
- The request must resolve the check-in through the associated habit and
  authenticated owner.
- Undo is allowed for an existing check-in only while its parent habit is
  active.
- Undo from a paused or archived habit is rejected; historical check-ins
  remain available and unchanged.
- Deleting a check-in commits atomically before adding success feedback.
- Undoing an already-removed check-in has no duplicate effect and should
  return the application's standard not-found or no-change response.
- Undo must not expose or alter another user's check-in.

## 7. Calendar and timezone rules

Use the same date and timezone rule as FR-04 for check-ins, due-today, and
weekly progress:

- Store dates as a calendar date, not a timestamp.
- Determine today using the application-configured timezone.
- A future date is relative to that configured calendar date.
- Monday-Sunday week boundaries use the configured timezone.
- Browser timezone and browser-supplied timestamps must not define
  completeness or future-date validation.
- The MVP's timezone may be configured for deployment; development and tests
  must explicitly set one known timezone.

## 8. Validation and feedback

- Malformed, invalid, or future dates produce plain-language feedback and do
  not change progress.
- Attempts on paused, archived, deleted, missing, or another user's habit
  are denied or reported as unavailable without changing data.
- A successful completion, duplicate completion, undo, or correction returns
  visible feedback and a tracker state that reflects the committed database
  state.
- Validation or storage failures do not display success confirmation.
- Database rollback must leave no partial check-in or partial correction.
- Feedback must not expose SQL details, credentials, private notes, or another
  user's records.
- Color is not the only means of showing complete, incomplete, or undone
  status.

## 9. Persistence behavior

Use Flask-SQLAlchemy and SQLite with an explicit transaction:

1. Load and authorize the parent habit.
2. Validate state and date.
3. Insert, update, or delete through SQLAlchemy.
4. Commit once.
5. Add success or no-change feedback after commit.

Use SQLAlchemy query constraints and unique database protection rather than
browser state. Enable SQLite foreign-key enforcement for application
connections. Use a date column or a canonical string representation only if
the implementation also guarantees valid calendar-date parsing and consistent
ordering.

The browser must not store check-ins as a source of truth.

## 10. Verification cases

Run these checks with pytest and the Flask test client using an isolated test
SQLite database.

1. Mark an owned active habit complete for today and verify one row is stored
   and the tracker shows it complete.
2. Submit the same habit and date twice and verify only one row exists and
   progress does not increase twice.
3. Backfill an owned active habit with a past date and verify it is stored
   in the corresponding history and week.
4. Attempt a backfill for yesterday, a date in the next Monday-Sunday week,
   or an old date with no lookback limit and verify valid past dates are
   accepted.
5. Attempt a completion for a malformed date and a future date and verify no
   row is created or progress changed.
6. Undo a recorded completion and verify it no longer contributes to progress.
7. Attempt undo for a paused or archived habit and verify the existing
   check-ins remain unchanged.
8. Correct a check-in from one past date to another and verify the existing
   row's date changes with no duplicate row.
9. Attempt to correct a check-in onto a date that already has another
   completion for the habit and verify both records remain unchanged.
10. Attempt create or undo requests for another user's habit or check-in and
    verify denial and no data change.
11. Attempt create or undo while signed out and verify no private data change.
12. Submit check-in forms with missing or invalid CSRF tokens and verify no
    row, date, or progress change occurs.
13. Simulate insert, update, or delete database failures and verify rollback,
    clear failure feedback, and no success-shaped response.
14. Test the configured timezone near UTC boundaries and verify today and
    future-date decisions use the application date consistently.
15. Test Monday-Sunday boundaries and verify a completion on Sunday does not
    affect Monday of the next week.

## 11. Out of scope

Partial completion, check-in notes, measurements, attachments, multiple
completions per date, streak scoring, notification-driven check-ins,
third-party imports, and check-ins for deleted or inactive habits.
