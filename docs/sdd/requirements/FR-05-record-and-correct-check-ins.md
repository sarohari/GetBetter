# FR-05 — Record and correct check-ins

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | FR-01, FR-04, FR-06, FR-07, FR-08 |

## Requirement

The application shall let a user mark an owned active habit complete for a
date and undo or correct that completion.

## Rationale

A low-friction check-in is the central action in a habit tracker. Users also
need to correct mistakes rather than have inaccurate data affect their
progress.

## User outcome

As a user, I can record what I completed and correct an accidental or
mistaken entry.

## Scope and rules

- A check-in records one completion for one habit on one calendar date.
- The MVP supports completion or not-completed; it does not require partial
  completion, notes, measurements, or attachments.
- The user can undo a completion from the tracking interface.
- A user can only create or change check-ins for their own habits.
- The application uses one consistent calendar-date and timezone rule
  throughout check-ins, due-today display, and progress calculations. The
  implementation details are to be defined in the specification.

## Acceptance criteria

1. Given an owned active habit, when the user marks it complete for a date,
   then the completion is saved and reflected in the tracker.
2. Given a recorded completion, when the user undoes it, then it no longer
   contributes to progress.
3. Given a completion for a date that is not today, when the product's
   supported correction flow is used, then the saved date is corrected
   without creating a duplicate completion.
4. Given a paused, archived, or deleted habit, when a user attempts to create a
   new check-in, then the app rejects the action.
5. Given a check-in belonging to another account, when a user attempts to
   view or change it, then the action is denied.

## Out of scope

Streaks, partial completion, free-text check-in notes, and third-party data
imports.

## Open questions for review

- Should users be allowed to backfill check-ins for past dates, or only
  correct dates already recorded? The exact backfill window is not defined in
  this draft.
