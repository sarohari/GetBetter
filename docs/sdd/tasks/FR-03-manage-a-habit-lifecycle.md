# Task — Implement habit lifecycle management

| Field | Value |
|---|---|
| Type | Functional implementation task |
| Status | Ready |
| Design | [FR-03 design](../design/FR-03-manage-a-habit-lifecycle.md) |
| Specification | [FR-03](../specs/FR-03-manage-a-habit-lifecycle.md) |
| Requirement | [FR-03](../requirements/FR-03-manage-a-habit-lifecycle.md) |

## Objective

Implement owner-scoped habit editing, pause/resume/archive transitions, and
explicit permanent deletion with a confirmation step.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- [FR-01 account access](./FR-01-account-access-and-data-isolation.md)
- [FR-02 habit model and creation](./FR-02-create-a-habit.md)
- [FR-04 schedule validation](./FR-04-set-a-habit-schedule-and-target.md)
- [FR-05 check-in model](./FR-05-record-and-correct-check-ins.md) for cascade
  deletion behavior

## Work items

- [ ] Add/verify lifecycle status schema and migration.
- [ ] Implement owner-scoped habit resolution returning the standard 404 for
  missing and foreign records.
- [ ] Implement edit GET/POST using FR-02 field rules and FR-04 schedule rules.
- [ ] Implement only allowed transitions: active→paused, paused→active,
  active/paused→archived.
- [ ] Use POST plus CSRF for each state change.
- [ ] Add delete confirmation page describing permanent check-in deletion;
  cancel must not submit a write.
- [ ] Delete habit and associated check-ins atomically on confirmed POST.
- [ ] Add success feedback only after commit; show recoverable failures and
  roll back.

## Acceptance criteria

1. Allowed transitions work; archived status cannot be resumed or changed
   through unsupported transitions.
2. Edits update fields without modifying existing check-ins.
3. Foreign/signed-out access and invalid CSRF never change data.
4. Confirmation warns that check-ins are deleted; cancel leaves all data
   intact.
5. Confirmed deletion removes habit and associated check-ins atomically.
6. A failed edit or delete does not report success or leave partial changes.
7. Controls and confirmation work by keyboard and without JavaScript.

## Verification

Test transition matrix, invalid source states, editing schedules, ownership,
CSRF, deletion cancel/confirm/cascade, rollback, and database failure using
the Flask test client.

## Out of scope

Unarchive, restore, recycle bin, bulk actions, and undoing deletion.
