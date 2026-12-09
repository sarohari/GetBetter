# Task — Implement habit lifecycle management

| Field | Value |
|---|---|
| Type | Functional implementation task |
| Status | Complete |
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
- [FR-10 personal rewards](./FR-10-personal-rewards.md) for reward-target
  removal, finalization, and habit-deletion restrictions

## Work items

- [x] Add/verify lifecycle status schema and migration.
- [x] Implement owner-scoped habit resolution returning the standard 404 for
  missing and foreign records.
- [x] Implement edit GET/POST using FR-02 field rules and FR-04 schedule rules.
- [x] Implement only allowed transitions: active→paused, paused→active,
  active/paused→archived.
- [x] Use POST plus CSRF for each state change.
- [x] Add delete confirmation page describing permanent check-in deletion;
  cancel must not submit a write.
- [x] Check for linked reward targets before offering deletion and recheck
  inside the delete transaction; reject deletion while any target still
  references the habit.
- [x] Coordinate with FR-10 target removal: permit removal from upcoming
  criteria, lock active/awaiting targets, and permit finalized unlinking
  while retaining the historical snapshot.
- [x] Delete habit and associated check-ins atomically on confirmed POST.
- [x] Add success feedback only after commit; show recoverable failures and
  roll back.

## Acceptance criteria

1. Allowed transitions work; archived status cannot be resumed or changed
   through unsupported transitions.
2. Edits update fields without modifying existing check-ins.
3. Foreign/signed-out access and invalid CSRF never change data.
4. Confirmation warns that check-ins are deleted; cancel leaves all data
   intact.
5. Deletion is blocked while any reward target links the habit, and the
   rejection leaves the habit, check-ins, and rewards unchanged.
6. After all eligible reward target links are removed, confirmed deletion
   removes the habit and check-ins atomically without changing finalized
   reward snapshots or outcomes.
7. A failed edit or delete does not report success or leave partial changes.
8. Controls and confirmation work by keyboard and without JavaScript.

## Verification

Test transition matrix, invalid source states, editing schedules, ownership,
CSRF, deletion cancel/confirm/cascade, linked-reward denial, finalized target
unlinking, rollback, and database failure using the Flask test client.

## Out of scope

Unarchive, restore, recycle bin, bulk actions, and undoing deletion.
