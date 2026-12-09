# FR-03 — Manage a habit lifecycle design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Implemented |
| Specification | [FR-03](../specs/FR-03-manage-a-habit-lifecycle.md) |
| Requirement | [FR-03](../requirements/FR-03-manage-a-habit-lifecycle.md) |
| Related designs | [FR-01](./FR-01-account-access-and-data-isolation.md), [FR-02](./FR-02-create-a-habit.md), [FR-04](./FR-04-set-a-habit-schedule-and-target.md), [FR-05](./FR-05-record-and-correct-check-ins.md), [FR-10](./FR-10-personal-rewards.md) |

## 1. Design goal

Allow owners to edit, pause, resume, archive, and explicitly delete their
habits. Preserve check-in history for retained states; delete associated
check-ins atomically only on confirmed permanent deletion. Prevent deletion
while a reward target still references the habit.

## 2. Routes

Use a protected habits blueprint. State changes use POST and Flask-WTF CSRF.

| Operation | Route/method |
|---|---|
| Edit | `GET` and `POST /habits/<habit_id>/edit` |
| Pause | `POST /habits/<habit_id>/pause` |
| Resume | `POST /habits/<habit_id>/resume` |
| Archive | `POST /habits/<habit_id>/archive` |
| Confirm deletion | `GET /habits/<habit_id>/delete` |
| Delete | `POST /habits/<habit_id>/delete` |

Resolve each habit using both its ID and `current_user.id`; return the same
not-found response for absent and foreign records. Never use a submitted
owner ID.

## 3. Domain and transaction behavior

Represent status as `active`, `paused`, or `archived`, enforced by server
validation and a database constraint where supported.

Allowed transitions:

- active → paused
- paused → active
- active or paused → archived
- any retained state → deleted, only after explicit confirmation and removal
  of every reward-target reference

Archived is terminal in the MVP. Reject invalid transitions without
modifying the record. Use an owned-record service/helper for lifecycle
transitions so route handlers do not duplicate state rules.

Edit fields reuse FR-02 validation and FR-04 schedule validation. Changing
details or schedule does not modify check-ins. A successful edit or state
transition commits before success feedback and redirects.

Before offering confirmation, query for reward targets linked to the habit.
If any exist, do not offer a delete form; explain that the user must remove
the habit from upcoming reward criteria or finalize the reward and unlink
its target first. Active and awaiting-decision targets cannot be removed.
For finalized rewards, unlinking clears only `habit_id`; the target name,
required count, resolved count, and reward outcome remain as an immutable
snapshot.

On the deletion POST, recheck reward-target references inside the
transaction. If any remain, reject the request with no changes. The
`RewardTarget.habit_id` foreign key is nullable after finalization and uses
`ON DELETE RESTRICT` as a database backstop. Once no target references the
habit, deletion confirmation explicitly warns that all associated check-ins
are permanently removed. Cancel uses a link and does not mutate data.
Confirmed deletion removes habit and check-ins in one transaction through a
configured cascade or explicit deletion. Roll back on any database error.

## 4. User interface

Expose lifecycle controls from the tracker or habit detail/manage view.
Render each action as an ordinary form with a visible button and CSRF token.
Keep delete visually distinct. When linked rewards block deletion, show
which rewards prevent it and a link to the relevant reward flow. Once
eligible, provide a dedicated confirmation page with keyboard-accessible
confirm and cancel actions. Communicate status in text, not color alone.

## 5. Verification

Test every allowed and rejected transition, edits preserving check-ins,
ownership denial, signed-out access, CSRF rejection, deletion cancel/confirm,
reward-target deletion guards, upcoming target removal, finalized unlink
preserving snapshots, cascade deletion after unlink, and simulated commit
failures. Confirm no failure path returns success feedback or partially
mutates a record.

## 6. Implementation tasks

1. Add/verify lifecycle schema and migration; integrate the restrictive
   reward-target relationship from FR-10.
2. Implement an owner-scoped habit resolver and transition rules.
3. Implement edit and lifecycle routes with atomic commits.
4. Add reward-reference checks to deletion confirmation and POST; reject
   deletion while a target link remains.
5. Add delete confirmation and check-in cascade behavior after all reward
   target links have been removed.
6. Add accessible templates and feedback, including reward-removal guidance.
7. Add transition, ownership, CSRF, rollback, reward-link, and deletion tests.

## 7. Out of scope

Unarchive, restore, recycle bin, bulk lifecycle actions, and deletion undo.
