# Task — Implement habit creation

| Field | Value |
|---|---|
| Type | Functional implementation task |
| Status | Ready |
| Design | [FR-02 design](../design/FR-02-create-a-habit.md) |
| Specification | [FR-02](../specs/FR-02-create-a-habit.md) |
| Requirement | [FR-02](../requirements/FR-02-create-a-habit.md) |

## Objective

Implement the authenticated, server-rendered habit creation form and persist
one valid active habit owned by the signed-in user.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- [FR-01 account access](./FR-01-account-access-and-data-isolation.md)
- The approved schedule contract in the [FR-04 design](../design/FR-04-set-a-habit-schedule-and-target.md)

## Work items

- [ ] Add/complete Habit model fields and migration for owner, name, category,
  description, schedule, status, and creation timestamp.
- [ ] Add authenticated `GET/POST /habits/new` with CSRF protection.
- [ ] Validate trimmed name (1–100 chars), category allowlist,
  optional description (0–50 chars), and explicit schedule.
- [ ] Implement schedule validation conforming to FR-04; persist daily target
  as null and valid weekly target as 1–7.
- [ ] Set owner from `current_user.id`; do not accept an owner field.
- [ ] Add accessible Jinja form, associated field errors, and cancel link.
- [ ] Commit before success flash/redirect; roll back and clearly report
  database failure.

## Acceptance criteria

1. Every supported category and both schedule types can be created and the
   saved record belongs to the authenticated user.
2. Invalid/missing values prevent writes and identify the relevant field.
3. Whitespace-only names are rejected; text is trimmed; blank description is
   stored as absent; overlong text is rejected, not truncated.
4. Daily habits have no weekly target; weekly habits have a valid target.
5. Signed-out and invalid-CSRF requests do not create records.
6. A forged owner ID cannot change the actual owner.
7. Failed database writes leave no partial row and show no success.

## Verification

Test field boundaries, category/schedule matrix, owner assignment, CSRF,
unauthenticated requests, and simulated commit failure using a temporary
SQLite database. Confirm the form works without JavaScript and at narrow
viewport width.

## Out of scope

Editing, lifecycle actions, duplicate detection, templates, recommendations,
custom categories, and images/icons.
