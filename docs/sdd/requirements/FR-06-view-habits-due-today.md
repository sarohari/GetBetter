# FR-06 — View habits due today

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | FR-01, FR-04, FR-05, FR-08 |

## Requirement

The application shall provide an authenticated user with a clear view of
active habits due today and their current completion status.

## Rationale

Users need one obvious place to see what they intended to do and record
progress without navigating through reports or settings.

## User outcome

As a user, I can open the app and quickly see what is due today and what I
have already completed.

## Scope and rules

- The view includes active daily habits due on the current date.
- The view includes active weekly-target habits and shows progress toward
  their current-week target.
- A weekly-target habit remains visible in today's view each day until its
  current-week target is met. Once met, it is no longer shown as due for the
  remainder of that week.
- Paused and archived habits do not appear in the active due-today list.
- Each listed habit has a visible completion status and an available
  check-in action.
- The view is scoped to the signed-in user's data.
- If no habits are due or none have been created, the app explains the state
  and provides an appropriate next action.

## Acceptance criteria

1. Given active daily and weekly-target habits, when the user opens today's
   view, then each applicable habit and its status are visible.
2. Given a habit completed today, when the user opens today's view, then it is
   shown as complete.
3. Given a paused or archived habit, when the user opens today's view, then it
   is not shown as an active item due today.
4. Given a user with no active habits, when they open today's view, then an
   empty state explains how to add a habit.
5. Given a user with habits due on a different date, when today's view is
   rendered, then those habits are not incorrectly presented as due today.
6. Given a weekly-target habit whose target has not been met, when the user
   opens today's view on any day of the current week, then the habit is shown
   with its current-week progress.
7. Given a weekly-target habit whose target has been met, when the user opens
   today's view for the remainder of that week, then the habit is not shown as
   due.

## Out of scope

Calendar integrations, notifications, and a configurable dashboard.
