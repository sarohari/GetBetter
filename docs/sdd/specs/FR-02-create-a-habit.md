# FR-02 — Create a habit

| Field | Value |
|---|---|
| Type | Functional specification |
| Status | Approved for implementation |
| Implements | [FR-02](../requirements/FR-02-create-a-habit.md) |
| Related requirements | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md), [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md), [FR-08](../requirements/FR-08-provide-validation-and-feedback.md), [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md), [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | MVP habit creation and persistence |

## 1. Purpose

Define the Flask request flow, form validation, and persistence behavior for
creating a habit. The flow creates an active habit owned by the authenticated
user and supports the categories and schedules defined by the requirements.

## 2. Entry and access

- Serve the form from a Flask view at `GET /habits/new`; accept submissions
  at `POST /habits/new`.
- Protect both requests with Flask-Login. A signed-out request is redirected
  to sign-in and must not create a habit.
- Render the form and responses using Jinja templates. Core creation works
  without JavaScript.
- Include a CSRF token in the Flask-WTF form; reject invalid or missing
  tokens without creating a habit.
- The form is reachable from the user's tracker and provides a clear way to
  return without saving.
- Derive the habit owner from Flask-Login's `current_user.id`. Do not accept
  an owner ID from the form as authority.

## 3. Form fields

| Form field | Required | Rules |
|---|---:|---|
| `name` | Yes | Trim surrounding whitespace; after trimming, must contain 1–100 characters. |
| `category` | Yes | Exactly one of `Health`, `Fitness`, `Hobbies`, or `Social`. |
| `description` | No | Trim surrounding whitespace; blank is treated as absent; maximum 50 characters. |
| `schedule_type` | Yes | Explicitly choose `daily` or `weekly`; do not silently select a schedule. |
| `weekly_target` | Conditional | Required for `weekly`; whole number from 1 through 7. Not applicable to `daily`. |

The 100-character name limit and 50-character description limit are defined
by FR-02.

## 4. Schedule behavior

- For a daily schedule, persist the schedule type as `daily` and no weekly
  target.
- For a weekly-target schedule, persist the schedule type as `weekly` and the
  selected integer target.
- When the user changes from weekly target to daily, clear the weekly-target
  value before submission.
- The weekly target is limited to 1–7 because FR-04 permits at most one
  completion per habit per calendar date and a week has seven days.
- Weekly boundaries and progress calculation follow FR-04; this form does
  not collect weekdays or times of day.

## 5. Validation and errors

- Validate all fields on the server using a Flask-WTF form and server-side
  schedule rules. Client-side hints may supplement, but never replace,
  server-side validation.
- Required fields that are missing, unknown categories, invalid schedule
  values, and invalid targets prevent creation.
- A description longer than 50 characters is rejected; it is never
  silently truncated.
- Validation feedback identifies the relevant field and describes how to
  correct it. Errors are not communicated by color alone.
- Associate each field's error message with its input in the Jinja template;
  use normal Jinja HTML autoescaping for submitted values.
- On validation failure, re-render the form with the user's submitted values
  preserved, except that invalid or unsafe values must not be rendered as
  executable markup.
- A storage failure displays a clear failure message and does not display a
  success confirmation. The write must be atomic so no partial habit is
  created.
- Duplicate habit names are allowed in the MVP; no duplicate warning or
  blocking behavior is required.

## 6. Persistence

On successful validation, create one `Habit` SQLAlchemy model in the
application's shared SQLite database using Flask-SQLAlchemy.

The record contains, at minimum:

- Stable habit identifier.
- Owner account identifier from the authenticated session.
- Trimmed name.
- One allowed category.
- Optional trimmed description, stored as absent when blank.
- Schedule type and weekly target when applicable.
- Active lifecycle status.
- Creation timestamp.

Use a non-null foreign key from `Habit.user_id` to the user table. Use nullable
`weekly_target` for daily habits and require a value from 1 through 7 for
weekly-target habits. Constrain category and schedule values to their
supported sets in server validation; add database constraints where they can
be enforced reliably in SQLite.

The owner field must be written by the server. Add the model through the
SQLAlchemy session and commit the transaction before reporting success. On a
database failure, roll back the transaction and show no success confirmation.
Use Flask-Migrate/Alembic to introduce or change the schema. The SQLite
database location and persistence constraints are defined by NFR-05 and
TECH-STACK.md.

## 7. Success behavior

1. The Flask-WTF form validates submitted field values and server-side
   schedule rules.
2. The view constructs the `Habit` from validated values and
   `current_user.id`, then commits it through Flask-SQLAlchemy.
3. After the commit succeeds, the view adds a concise success flash message
   and redirects to today's tracker view.
4. The tracker displays the new habit according to its schedule.

The success response must not be returned before the record is committed.

## 8. Verification cases

Run these checks with pytest and the Flask test client, using a test-only
SQLite database as required by TECH-STACK.md.

1. Create a habit with each of the four supported categories and verify that
   it is saved under the signed-in user's account.
2. Create a daily habit and verify that it has no weekly target.
3. Create a weekly-target habit with targets 1 and 7; verify both are saved.
4. Submit a missing or whitespace-only name, a name longer than 100
   characters, an unsupported category, a missing schedule, and an invalid
   weekly target; verify each submission is rejected with field-specific
   feedback and creates no record.
5. Submit a 50-character description and verify it is saved; submit a
   51-character description and verify it is rejected rather than truncated.
6. Submit a blank optional description and verify it is stored as absent.
7. Attempt creation while signed out and verify no record is created.
8. Attempt to forge an owner identifier in the form and verify that the
   created record, if valid, belongs only to the authenticated user.
9. Simulate a database write failure and verify no partial record or
   success-shaped response is produced.
10. Create two habits with the same name for one account and verify both are
    allowed.

## 9. Out of scope

Editing existing habits, custom categories, habit templates, images, icons,
recommendations, duplicate detection, and importing habits.

