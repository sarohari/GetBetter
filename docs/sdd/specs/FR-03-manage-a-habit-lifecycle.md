# FR-03 - Manage a habit lifecycle

| Field | Value |
|---|---|
| Type | Functional specification |
| Status | Approved for implementation |
| Implements | [FR-03](../requirements/FR-03-manage-a-habit-lifecycle.md) |
| Related requirements | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md), [FR-02](../requirements/FR-02-create-a-habit.md), [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md), [FR-05](../requirements/FR-05-record-and-correct-check-ins.md), [FR-07](../requirements/FR-07-review-progress.md), [FR-08](../requirements/FR-08-provide-validation-and-feedback.md), [FR-10](../requirements/FR-10-personal-rewards.md), [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md), [NFR-03](../requirements/NFR-03-protect-personal-data.md), [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | MVP habit editing, lifecycle changes, ownership checks, confirmation, and reward-aware deletion |

## 1. Purpose

Define the Flask request flows, validation, persistence, and authorization
rules for changing a habit after creation. The lifecycle has three retained
states: `active`, `paused`, and `archived`. Deletion removes the habit and
its check-ins permanently.

## 2. Entry and access

- Protect every lifecycle view and state-changing request with Flask-Login.
- A signed-out request redirects to sign-in and does not change any record.
- Resolve each requested habit with a SQLAlchemy query constrained by both
  the habit ID and `current_user.id`. Do not trust a submitted owner ID.
- Return the application's standard not-found response for a missing habit
  or another user's habit so ownership is not disclosed.
- Render the UI with Jinja templates and use ordinary HTML forms. Lifecycle
  operations must work without JavaScript.
- Protect every state-changing POST request with Flask-WTF CSRF validation.
- Serve edit, pause, resume, archive, and delete actions from controls that
  are reachable from the signed-in user's tracker or habit management view.

## 3. Routes and request methods

| Operation | Route | Method | Result |
|---|---|---|---|
| Edit form | `/habits/<habit_id>/edit` | `GET` | Render editable active, paused, or archived habit |
| Save edit | `/habits/<habit_id>/edit` | `POST` | Validate and update the habit |
| Pause | `/habits/<habit_id>/pause` | `POST` | Set an active habit to `paused` |
| Resume | `/habits/<habit_id>/resume` | `POST` | Set a paused habit to `active` |
| Archive | `/habits/<habit_id>/archive` | `POST` | Set an active or paused habit to `archived` |
| Deletion confirmation | `/habits/<habit_id>/delete` | `GET` | Render a clear deletion-confirmation page |
| Delete | `/habits/<habit_id>/delete` | `POST` | Permanently delete the habit and check-ins |

The route names and URL prefix are implementation conventions and may be
organized by a Flask blueprint. The behavior, method restrictions, ownership
checks, and confirmation requirements are normative.

## 4. Lifecycle states and transitions

The habit lifecycle is:

| From | Action | To | Allowed |
|---|---|---|---|
| `active` | Pause | `paused` | Yes |
| `paused` | Resume | `active` | Yes |
| `active` | Archive | `archived` | Yes |
| `paused` | Archive | `archived` | Yes |
| `archived` | Pause, resume, or archive | No state change | No |
| Any retained state | Delete | Deleted record | Yes, if owned and no reward target references it |

- Pausing is reversible through resume.
- Archiving is terminal in the MVP. The specification provides no unarchive
  or restore-deleted action.
- An archived habit may be edited, but it remains archived.
- Reject an invalid lifecycle transition and explain that the habit is already
  in that state or cannot be changed in the requested way.
- Repeatedly submitting a valid idempotent action may be treated as an
  unchanged state with appropriate feedback. It must not create a second
  state or duplicate a record.

Only active habits are eligible for new check-ins. Paused and archived habits
are excluded from due-today tracking and may not receive new check-ins.
Existing check-ins remain unchanged for pause and archive operations.

## 5. Editing

The edit form uses the same field rules and allowed values as FR-02 and
FR-04:

| Form field | Required | Rules |
|---|---:|---|
| `name` | Yes | Trim surrounding whitespace; after trimming, contain 1–100 characters. |
| `category` | Yes | Exactly one of `Health`, `Fitness`, `Hobbies`, or `Social`. |
| `description` | No | Trim surrounding whitespace; blank is absent; maximum 50 characters. |
| `schedule_type` | Yes | Explicitly choose `daily` or `weekly`; do not silently select. |
| `weekly_target` | Conditional | Required for `weekly`; whole number from 1 through 7. Not applicable to `daily`. |

Server-side validation is mandatory. When validation fails, re-render the
edit form with submitted values preserved and field-specific feedback.
Use Jinja HTML autoescaping and associate errors with their inputs. Invalid or
unsafe values must not be rendered as executable markup.

On success:

1. Update the owned habit only.
2. Trim the name and description and store a blank description as absent.
3. Persist `daily` with no target or `weekly` with the selected 1–7 target.
4. Commit the transaction before showing success.
5. Add a visible success flash and redirect to today's tracker or the habit
   management view.

Editing a name, category, description, or schedule does not create or delete
check-ins and does not redate existing check-in records. Schedule changes
apply going forward for due-today and progress display. Existing check-in
dates remain retained; no edit may silently alter or remove them.

## 6. Pause and resume

- Pause accepts no habit fields beyond the CSRF token.
- Pause changes only an owned active habit to `paused`.
- Resume changes only an owned paused habit to `active`.
- The server reloads the record and rechecks ownership and source state
  immediately before the write.
- A successful pause or resume commits atomically before adding a success
  flash and redirecting.
- A paused habit retains its name, description, category, schedule, target,
  and past check-ins.
- Resume restores the habit to active tracking according to its current
  schedule and target.

## 7. Archive

- Archive accepts no habit fields beyond the CSRF token.
- Archive changes only an owned active or paused habit to `archived`.
- An archived habit is omitted from due-today tracking and cannot receive
  new check-ins.
- Archiving does not delete or modify existing check-ins.
- Past check-ins remain available to history views for the signed-in owner,
  as defined by FR-07.
- The server commits the status change before reporting success.

## 8. Delete confirmation and deletion

The deletion action is distinct from pause and archive.

- `GET /habits/<habit_id>/delete` renders a confirmation page for an owned
  habit. The page must disclose that deleting the habit also permanently
  deletes all associated check-ins.
- The confirmation page provides an explicit cancel control that does not
  submit a state-changing request.
- Before rendering a usable confirmation, check whether any reward target
  still references the habit. If so, explain that the habit cannot be deleted
  until the user removes it from every applicable reward.
- An upcoming reward target can be removed from its criteria before the
  period begins. Targets in active or awaiting-decision rewards are locked;
  the user must finalize those rewards before unlinking the habit.
- A finalized reward target can be unlinked. Preserve its habit-name,
  required-count, resolved-progress, and outcome snapshots as history.
  Unlinking must not revise the finalized outcome.
- `POST /habits/<habit_id>/delete` requires valid CSRF protection and a clear
  confirmation field or control indicating the user confirmed deletion.
- Cancelling or following the cancel link leaves the habit and check-ins
  unchanged.
- Recheck for reward target references during the delete transaction. If any
  remain, reject deletion with clear feedback and leave the habit, check-ins,
  reward targets, and reward outcomes unchanged.
- On successful validation and confirmation, delete the habit and associated
  check-ins in one SQLAlchemy transaction.
- Configure the database relationship or explicit deletion logic so both the
  habit and all check-ins are removed atomically. SQLite foreign-key
  enforcement must be enabled for application connections.
- Use a restrictive reward-target foreign key as a database-level backstop.
  A habit may be deleted only after upcoming target rows have been removed
  and finalized target rows have been explicitly unlinked.
- A database error rolls back the transaction and produces a clear recoverable
  error. It must not report deletion as successful or leave a partially
  deleted habit.
- On success, add a visible deletion flash and redirect to today's tracker or
  the habit management view.
- Deleted records are not restorable and no recycle-bin or restore action is
  provided.

## 9. Failure and feedback behavior

- Invalid edit fields produce field-specific, plain-language feedback and do
  not commit an update.
- Invalid lifecycle transitions explain that the action cannot be performed
  and do not alter the record.
- Storage failures show an explicit failure message and do not display a
  success confirmation or discard already entered edit values.
- Success feedback identifies edit, pause, resume, archive, or delete actions
  clearly.
- Unexpected errors must not expose SQL, stack traces, credentials, or
  another user's habit or check-in data.

## 10. Data model boundary

The existing `Habit` model has a lifecycle status of `active`, `paused`, or
`archived`. Add or retain status as a constrained SQLAlchemy column and
extend a Flask-Migrate/Alembic migration if the status column does not yet
exist.

Use a stable habit identifier and a non-null foreign key to the owning
account. Check-ins remain associated with their parent habit and are
authorized through the same owner relationship. A reward target's habit
reference is nullable only after the reward is finalized; it uses restrictive
delete behavior so a linked habit cannot be deleted accidentally. The
finalized target snapshot remains after unlinking.

Deleting a habit must remove each associated check-in. The implementation
must not leave orphaned check-ins. Browser storage is not a lifecycle source
of truth.

## 11. Verification cases

Run these checks with pytest and the Flask test client using an isolated test
SQLite database.

1. Edit an owned active habit and verify that name, category, description,
   daily or weekly schedule, and target are updated.
2. Submit an invalid edited name, category, description, or target and verify
   that no lifecycle or detail change is committed.
3. Pause an owned active habit and verify it is omitted from due-today
   tracking and can no longer accept a new check-in.
4. Resume a paused habit and verify it returns to active tracking according
   to its current schedule.
5. Archive an owned active habit and verify it leaves active tracking while
   its prior check-ins remain available in history.
6. Archive an owned paused habit and verify the result is archived.
7. Attempt pause, resume, or archive on an invalid source state and verify
   that no unintended state change occurs.
8. Open deletion confirmation for an owned habit with no reward target links
    and verify the page states that check-ins will also be deleted.
9. Attempt deletion while the habit is linked to an upcoming reward and
    verify deletion is blocked until the target is removed.
10. Attempt deletion while the habit is linked to an active or
     awaiting-decision reward and verify deletion is blocked; after finalizing
     and unlinking the target, verify the historical reward snapshot remains.
11. Cancel deletion and verify the habit and check-ins remain unchanged.
12. Confirm eligible deletion and verify the habit and all associated
     check-ins are deleted in one transaction.
13. Race or bypass application-level checks and verify the restrictive
     foreign key prevents deletion while any reward target still references
     the habit.
14. Attempt edit or lifecycle POST requests for another account's habit and
     verify denial with no record change.
15. Attempt lifecycle requests while signed out and verify no record change.
16. Submit lifecycle forms with missing or invalid CSRF tokens and verify that
     no state or check-in data changes.
17. Simulate edit or delete database failures and verify rollback, clear
     failure feedback, and no success-shaped response.
18. With keyboard-only and narrow-viewport testing, verify lifecycle controls,
     edit feedback, and deletion confirmation are usable and readable.

## 12. Out of scope

Restore of deleted records, unarchive, bulk lifecycle operations, recycle
bins, custom lifecycle states, account deletion, check-in retention after
habit deletion, and lifecycle analytics.
