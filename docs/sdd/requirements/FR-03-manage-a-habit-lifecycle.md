# FR-03 — Manage a habit lifecycle

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P0 — MVP |
| Status | Approved for implementation |
| Related requirements | FR-01, FR-02, FR-04, FR-05, FR-10 |

## Requirement

The application shall let a user edit, pause, resume, archive, and delete
their own habits.

## Rationale

Plans change. Users need to adjust or stop tracking a habit without being
forced to keep an outdated item in their daily view.

## User outcome

As a user, I can keep my tracker relevant by changing or stopping habits I no
longer want to follow.

## Scope and rules

- Editing a habit updates its name, category, optional description, and
  schedule.
- A paused or archived habit is not presented as due for current tracking.
- Pausing is reversible; a user can resume a paused habit.
- Archiving removes a habit from active tracking while retaining its past
  check-ins for historical progress.
- Deletion is a distinct, destructive action and must require a clear
  confirmation before it is performed.
- A habit linked to any personal reward target cannot be deleted until the
  user removes or unlinks it from every reward target. Targets in upcoming
  rewards may be removed; targets in active or unresolved rewards remain
  locked until the reward is finalized. A finalized target may be unlinked
  while preserving its historical snapshot and outcome.
- On deletion, the habit and its associated check-ins are deleted. This
  consequence must be disclosed in the confirmation.
- All lifecycle actions are limited to the habit's owner.

## Acceptance criteria

1. Given an owned active habit, when the user edits and saves it, then the
   updated details are shown in the tracker.
2. Given an owned active habit, when the user pauses it, then it is omitted
   from due-today tracking; when resumed, it can be tracked again according to
   its schedule.
3. Given an owned active habit, when the user archives it, then it is omitted
   from active tracking and its prior check-ins remain available in history.
4. Given an owned habit with no reward target links, when the user requests
   deletion, then the app explains that its check-ins will also be deleted
   and requires confirmation.
5. Given an unconfirmed deletion, when the user cancels, then the habit and
   check-ins remain unchanged.
6. Given a habit owned by another account, when a user attempts any lifecycle
   action, then the action is denied and the record remains unchanged.
7. Given a habit linked to one or more reward targets, when the user attempts
   deletion, then deletion is blocked and the linked reward(s) and habit
   remain unchanged.
8. Given a habit has been removed or unlinked from every reward target, when
   the user confirms deletion, then the habit and its associated check-ins
   can be deleted without changing any finalized reward snapshot or outcome.

## Out of scope

Restoring deleted records, bulk operations, and a recycle bin.
