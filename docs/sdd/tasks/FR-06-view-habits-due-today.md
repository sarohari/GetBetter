# Task — Implement the due-today tracker

| Field | Value |
|---|---|
| Type | Functional implementation task |
| Status | Ready |
| Design | [FR-06 design](../design/FR-06-view-habits-due-today.md) |
| Specification | [FR-06](../specs/FR-06-view-habits-due-today.md) |
| Requirement | [FR-06](../requirements/FR-06-view-habits-due-today.md) |

## Objective

Build the authenticated tracker that derives due status and completion
actions from owned active habits and current-date check-ins.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- [FR-01 account access](./FR-01-account-access-and-data-isolation.md)
- Schedule/calendar behavior from [FR-04](./FR-04-set-a-habit-schedule-and-target.md)
- Check-in operations from [FR-05](./FR-05-record-and-correct-check-ins.md)
- Feedback and accessibility conventions from
  [FR-08](./FR-08-provide-validation-and-feedback.md) and
  [NFR-02](./NFR-02-responsive-and-accessible-use.md)

## Work items

- [ ] Implement one primary authenticated tracker route.
- [ ] Query only the user's active habits and necessary current-day/week
  check-ins.
- [ ] Project daily complete/incomplete state and weekly distinct count/
  target on the server.
- [ ] Include daily habits whether complete or incomplete; include weekly
  habits only until target is met.
- [ ] Render POST/CSRF complete and undo actions based on current state.
- [ ] Add distinct empty states for no active habits and no items due.
- [ ] Render semantic, responsive Jinja markup with visible text states and
  keyboard focus.

## Acceptance criteria

1. Daily habits show today's complete/incomplete state and matching action.
2. Weekly progress is accurate, and met targets are omitted for the rest of
   the configured week.
3. Paused/archived habits and other users' data are absent.
4. Empty states are distinguishable from query failures.
5. The page reflects committed check-in/undo state and displays feedback.
6. Core tracker and actions work without JavaScript and without horizontal
   scrolling at narrow viewports.

## Verification

Test schedule/lifecycle states, counts and week boundaries, duplicate
completion, empty states, owner isolation, signed-out access, failed query/
write behavior, and keyboard/narrow viewport usability.

## Out of scope

Calendar navigation, widgets, notifications, integrations, analytics, charts,
and custom due rules.
