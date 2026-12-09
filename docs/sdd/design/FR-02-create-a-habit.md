# FR-02 — Create a habit design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [FR-02](../specs/FR-02-create-a-habit.md) |
| Requirement | [FR-02](../requirements/FR-02-create-a-habit.md) |
| Related designs | [FR-01](./FR-01-account-access-and-data-isolation.md), [FR-04](./FR-04-set-a-habit-schedule-and-target.md), [FR-08](./FR-08-provide-validation-and-feedback.md) |

## 1. Design goal

Provide a server-rendered, authenticated workflow that creates exactly one
active habit owned by the signed-in user after all fields validate and the
database transaction commits.

## 2. Route and form

Implement a habits blueprint with:

| Route | Method | Behavior |
|---|---|---|
| `/habits/new` | GET | Render an empty creation form |
| `/habits/new` | POST | Validate, persist, then redirect to the tracker |

Use a Flask-WTF form with `name`, `category`, `description`,
`schedule_type`, and conditional `weekly_target`. Include CSRF protection.
Do not include an owner field. A cancel link returns to the tracker without
submitting.

## 3. Validation and persistence

- Trim `name`; require 1–100 characters after trimming.
- Require one of `Health`, `Fitness`, `Hobbies`, or `Social`.
- Trim `description`; blank becomes absent; reject more than 50 characters.
- Require explicit `daily` or `weekly` selection.
- For `daily`, store `weekly_target=NULL`; for `weekly`, require integer 1–7.
- Reuse FR-04 schedule validation rather than duplicating schedule rules.
- Derive the owner exclusively from `current_user.id`.
- Construct the record only from validated values and set lifecycle state to
  `active`.
- Commit once. Add success feedback and redirect only after the commit.
- On storage failure, roll back and show an explicit failure, not success.

Use Jinja autoescaping and preserve submitted values after validation errors.
Associate field errors with inputs using labels and `aria-describedby`.

## 4. Template behavior

Render a semantic page heading and one form in the main landmark. Provide
visible labels, field-specific help/errors, a clear save action, and a
non-submitting cancel link. The schedule target is relevant only for weekly
habits; server validation remains authoritative if JavaScript toggles its
visibility.

Use existing local styles and accessible focus/spacing conventions. No
JavaScript is required to submit a valid form.

## 5. Verification

Test valid create flows for every category, daily and weekly schedules,
boundary name/description lengths, and optional blank descriptions. Test
missing/invalid fields, unauthenticated access, forged owner fields, CSRF
rejection, and database rollback. Assert the record owner and stored
normalized values, not just the HTTP response.

## 6. Implementation tasks

1. Add the Habit model/migration fields required by FR-02 if not already
   supplied by schema tasks.
2. Implement the WTForms validation and shared schedule rules.
3. Implement authenticated GET/POST routes and atomic persistence.
4. Add the accessible Jinja form and local CSS.
5. Add focused Flask client tests for success, validation, ownership, CSRF,
   and failure behavior.

## 7. Out of scope

Editing, lifecycle actions, duplicate detection, custom categories,
templates, recommendations, and image/icon selection.
