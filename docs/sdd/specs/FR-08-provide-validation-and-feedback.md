# FR-08 - Provide validation and feedback

| Field | Value |
|---|---|
| Type | Functional specification |
| Status | Approved for implementation |
| Implements | [FR-08](../requirements/FR-08-provide-validation-and-feedback.md) |
| Related requirements | [FR-02](../requirements/FR-02-create-a-habit.md), [FR-03](../requirements/FR-03-manage-a-habit-lifecycle.md), [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md), [FR-05](../requirements/FR-05-record-and-correct-check-ins.md), [FR-06](../requirements/FR-06-view-habits-due-today.md), [FR-07](../requirements/FR-07-review-progress.md), [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md), [NFR-06](../requirements/NFR-06-supportive-progress-language.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | MVP validation, success, empty-state, and recoverable-error feedback |

## 1. Purpose

Define consistent server-rendered feedback for create, edit, lifecycle,
check-in, undo, and progress workflows.

## 2. Validation feedback

- Required and invalid fields use plain-language messages.
- Each field error explains how to correct the submitted value.
- Associate an error with its form input using labels, `aria-describedby`,
  or equivalent semantic markup.
- Preserve valid and submitted values after validation failure.
- Do not silently discard or truncate invalid input.
- Do not communicate feedback by color alone.
- Re-render through Jinja with normal HTML escaping.

Validation feedback must be deterministic and server-side. Client JavaScript
may provide additional hints but never replaces server validation.

## 3. Success feedback

Successful committed actions show a visible confirmation:

- Habit created.
- Habit edited.
- Habit paused.
- Habit resumed.
- Habit archived.
- Habit deleted.
- Check-in recorded.
- Check-in undone.
- Check-in date corrected.

The confirmation must be added after the transaction commits and the rendered
state must reflect the committed database state. The application must not
return success before a write commits.

## 4. Empty states

Differentiate empty states from loading and failures:

- No habits created: explain and offer a create-habit action.
- No habits due today: explain which active items are unavailable or complete.
- No recent check-ins: explain that no activity is recorded in the period.
- Archived progress: explain that retained history is shown where applicable.

Use concise text and a relevant next action where one exists.

## 5. Recoverable failures

- Validation, CSRF rejection, ownership denial, invalid lifecycle transition,
  and database failures show a clear failure or denial.
- Database rollback must leave no partial create, edit, lifecycle, or
  check-in change.
- Recoverable failures must not show success styling or success flash messages.
- Form values needed for correction remain available unless unsafe to render.
- Unexpected errors are logged in the server only and not exposed to the user
  as stack traces or private SQL details.

## 6. Privacy and language

- Error messages must not reveal credentials, password hashes, SQL, private
  records, or another account's data.
- Record-specific ownership denial uses the application's standard not-found
  response where appropriate.
- Progress language remains factual and supportive; missed dates are not
  described as personal failure.
- No punitive streak, grade, or loss language is introduced.

## 7. Accessibility

- Feedback messages have visible text and appropriate semantic placement.
- Form errors identify the relevant input.
- Focus moves or is clearly retained where the framework or browser can
  communicate the failed action.
- Core pages and feedback remain usable with keyboard and narrow viewports.

## 8. Verification cases

1. Submit invalid habit details and verify field-specific feedback and
   preserved submitted values.
2. Successfully create, edit, check in, undo, pause, resume, archive, and
   delete and verify visible confirmation.
3. Simulate storage failures and verify rollback and no success-shaped output.
4. Verify a missing habits, due-today, or progress state is distinguishable
   from loading and error states.
5. Verify invalid CSRF submissions produce failure and no data change.
6. Verify ownership denial does not disclose another user's record.

## 9. Out of scope

In-app support chat, configurable user notification preferences, and
diagnostic reporting UI.
