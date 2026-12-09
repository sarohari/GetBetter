# Task — Implement personal rewards for habit goals

| Field | Value |
|---|---|
| Type | Functional implementation task |
| Status | Complete |
| Design | [FR-10 design](../design/FR-10-personal-rewards.md) |
| Specification | [FR-10](../specs/FR-10-personal-rewards.md) |
| Requirement | [FR-10](../requirements/FR-10-personal-rewards.md) |

## Objective

Implement private, date-bounded habit rewards with owner-scoped target
progress, homepage reminders, and an end-of-period outcome flow based on the
reviewed FR-10 specification and design.

## Prerequisites

- Approval of [FR-10](../requirements/FR-10-personal-rewards.md).
- Approval of the [FR-10 specification](../specs/FR-10-personal-rewards.md).
- Approval of the [FR-10 design](../design/FR-10-personal-rewards.md).
- Coordinated approval of the [FR-03 habit-deletion rule](../requirements/FR-03-manage-a-habit-lifecycle.md)
  and its related specification, design, and task updates.

## Work items

- [x] Implement upcoming-target removal and finalized-target unlinking while
  retaining the finalized reward snapshot and outcome.
- [x] Reject target removal while a reward is active or awaiting an outcome.
- [x] Enforce the habit-deletion guard until all reward target links are
  removed; preserve the outcome snapshot after unlinking.
- [x] Add reward and target SQLAlchemy models, constraints, relationships,
  migration, and model exports.
- [x] Implement authenticated reward list, create/edit, detail, resolve, and
  outcome routes with owner-scoped queries and CSRF-protected POST forms.
- [x] Implement validation for inclusive date ranges, habit selection,
  distinct target habits, target-day counts, and the required-target rule.
- [x] Add an atomic progress-resolution service that snapshots per-target
  counts and records either an earned result or an awaiting-decision state.
- [x] Require an explicit POST review action after the period ends; ensure
  later check-in corrections do not alter a saved snapshot or reopen a
  finalized outcome.
- [x] Add atomic consolation and not-obtained outcome handling, including
  duplicate/invalid submission protection and explicit storage-error feedback.
- [x] Add bounded, owner-scoped check-in aggregation and the specified
  capped-average 90% consolation suggestion.
- [x] Add accessible server-rendered create/edit, list, detail, and
  end-of-period outcome templates.
- [x] Add active and unresolved reward summaries to the authenticated
  homepage.
- [x] Apply responsive and supportive-language styling consistent with
  NFR-02 and NFR-06.
- [x] Add tests for authorization, CSRF, validation, date boundaries,
  progress aggregation, success rules, resolution, outcome persistence,
  deletion behavior, and query/transaction failures.

## Acceptance criteria

1. A signed-in user can create a reward with an inclusive custom date range,
   one or more measurable habit targets, and an all-target or minimum-target
   success rule.
2. Reward creation and edits reject invalid dates, target counts, duplicate
   or foreign habits, and invalid success thresholds without partial writes.
3. Active rewards appear on the homepage with completed/required counts for
   each target, using distinct check-in dates within the reward period.
4. Users cannot edit reward criteria after the period begins; another user's
   reward or habits cannot be read or changed.
5. A reward cannot be resolved before the first calendar date after its end
   date. Resolving a met reward records **Earned**; resolving an unmet reward
   stores target-count snapshots and awaits the user's choice.
6. An awaiting reward lets the user defer, choose **Consolation**, or choose
   **Not obtained**. A valid choice is stored once and displayed with its
   saved progress snapshot.
7. The consolation suggestion follows the approved 90% formula and never
   chooses an outcome on the user's behalf.
8. Upcoming targets can be removed only if a valid non-empty criteria list
   and success rule remain. Active and awaiting-decision targets cannot be
   removed.
9. Finalized targets can be unlinked without changing the saved target or
   outcome snapshot. Habit deletion is denied until all reward target links
   are removed.
10. Empty, invalid, foreign, CSRF, and storage-error cases use explicit,
   supportive feedback and do not produce partial or success-shaped results.
11. Reward flows are usable with keyboard and assistive technology, reflow on
   narrow screens, and do not rely on color alone.

## Verification

Verified with `PYTHONPATH=src .venv/bin/pytest -q` (59 passed),
Ruff on the changed Python files, an Alembic upgrade against an isolated
SQLite database, and `git diff --check`.

## Out of scope

Purchasing or payment integrations, external activity verification,
background workers, notifications outside the homepage, social sharing,
leaderboards, and deleting habits while linked reward targets remain.
