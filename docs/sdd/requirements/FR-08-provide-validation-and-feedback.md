# FR-08 — Provide validation and feedback

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | FR-02, FR-03, FR-04, FR-05, FR-06, FR-07 |

## Requirement

The application shall provide clear feedback for user actions, invalid input,
empty states, and recoverable errors.

## Rationale

Users need to understand whether an action succeeded and how to correct
invalid input, especially in a small app with a simple interface.

## User outcome

As a user, I can tell what happened after an action and what to do next when
something needs attention.

## Scope and rules

- Required and invalid fields are identified in plain language.
- Validation feedback explains how to correct the input; it does not rely
  only on color.
- Successful create, edit, check-in, undo, archive, and delete actions provide
  visible confirmation.
- Empty states explain why a list or history is empty and offer a relevant
  next step where applicable.
- Recoverable errors do not display a success message or silently discard
  user input.
- Error messages do not expose credentials, internal stack traces, or another
  user's data.

## Acceptance criteria

1. Given invalid habit details, when the user submits them, then the app
   identifies the problem and keeps the user on a path to correct it.
2. Given a successful action, when it completes, then the interface reflects
   the saved state and gives visible confirmation.
3. Given a recoverable failure, when the action cannot be completed, then the
   app communicates failure and does not present the action as successful.
4. Given an empty habits or progress view, when displayed, then the user can
   distinguish an empty state from a loading or error state.

## Out of scope

In-app support chat, diagnostic reporting, and user-configurable message
preferences.
