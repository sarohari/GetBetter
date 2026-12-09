# FR-10 — Personal rewards for habit goals design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Implemented |
| Specification | [FR-10](../specs/FR-10-personal-rewards.md) |
| Requirement | [FR-10](../requirements/FR-10-personal-rewards.md) |
| Related designs | [FR-01](./FR-01-account-access-and-data-isolation.md), [FR-03](./FR-03-manage-a-habit-lifecycle.md), [FR-04](./FR-04-set-a-habit-schedule-and-target.md), [FR-05](./FR-05-record-and-correct-check-ins.md), [FR-07](./FR-07-review-progress.md), [NFR-02](./NFR-02-responsive-and-accessible-use.md), [NFR-03](./NFR-03-protect-personal-data.md), [NFR-06](./NFR-06-supportive-progress-language.md) |

## 1. Design goal

Add a server-rendered, owner-scoped reward flow that stores date-bounded
habit targets, projects progress from existing check-ins, and records the
user's final outcome without adding a background worker or external service.

This design incorporates the product-owner decisions to block deletion while
a reward references a habit, preserve finalized reward snapshots, and use an
explicit POST action to resolve a reward.

## 2. Application structure

- Add a `rewards` Flask blueprint and register it in the application factory.
- Keep reward routes, forms, and progress projection in the new rewards
  package. Add reward models to `src/hitchstep/models/` and export them from
  `models/__init__.py`.
- Reuse the existing Flask-Login, Flask-WTF, SQLAlchemy, application
  timezone, flash-message, and error conventions.
- Keep core create, edit, review, and outcome operations functional with
  server-rendered forms; JavaScript is not required.
- Extend the existing authenticated Today page with a reward summary. Add
  dedicated list, create/edit, and detail/review templates under
  `templates/rewards/`.

## 3. Data model and migration

Add two SQLAlchemy entities in one Alembic migration:

### `PersonalReward`

- Stable integer primary key and non-null `user_id` foreign key to `users`.
- Non-empty reward description.
- Inclusive `start_date` and `end_date` calendar-date columns.
- Positive `required_target_count`, no greater than the number of associated
  targets.
- `success_mode` constrained to `all` or `minimum`. For `all`,
  `required_target_count` equals the current target count; for `minimum`, it
  stores the configured count. This preserves the selected rule when an
  upcoming reward target is removed.
- Nullable outcome with constrained values `awaiting_decision`, `earned`,
  `consolation`, or `not_obtained`.
- Nullable `resolved_at` timestamp. Set it when progress is snapshotted. If
  criteria are met, set `earned` and `finalized_at` in that transaction.
- Nullable `finalized_at` timestamp. Set it when an earned, consolation, or
  not-obtained outcome becomes final; for consolation/not-obtained, set it
  when the user submits their choice.
- Relationship to its targets. Reward deletion is not part of this feature's
  behavior.

### `PersonalRewardTarget`

- Stable integer primary key, non-null `reward_id` foreign key, and a
  positive `required_days` integer.
- Nullable `habit_id` foreign key to `habits` with `ON DELETE RESTRICT`, and
  a unique constraint on `(reward_id, habit_id)`. A linked habit cannot be
  deleted until the user removes or unlinks this target.
- Store `completed_days_at_resolution` as nullable. It is populated
  atomically when the period is resolved and used for the final outcome
  display.
- Store a habit-name snapshot when the target is created. If the habit is
  unlinked from a finalized reward, retain the name, requirement, resolved
  progress, and reward outcome as historical data.
- Permit `habit_id = NULL` only after a terminal reward outcome is saved and
  `completed_days_at_resolution` is not null. Enforce this transition in the
  service; a detached target is history, not an editable criterion.

Add database checks for valid date order, positive day counts, and allowed
outcome values where supported. Validate the cross-row conditions for
`required_target_count` and target count in the service transaction because
a simple row-level check cannot enforce them.

## 4. Routes, ownership, and transactions

Register a rewards blueprint with these proposed operations:

- `GET /rewards`: list the signed-in user's rewards.
- `GET, POST /rewards/new`: create reward details and one or more targets.
- `GET, POST /rewards/<reward_id>/edit`: edit only before `start_date`.
- `GET /rewards/<reward_id>`: show progress or the saved outcome.
- `POST /rewards/<reward_id>/resolve`: resolve only after the inclusive end
  date.
- `POST /rewards/<reward_id>/outcome`: save a consolation/not-obtained
  choice only while awaiting the user's decision.
- `POST /rewards/<reward_id>/targets/<target_id>/remove`: remove an upcoming
  target or unlink a finalized target while retaining its history.

For every operation:

1. Load a reward constrained by both `reward_id` and `current_user.id`.
2. Load selected habits constrained by `current_user.id`; never accept an
   owner ID from the client.
3. Validate dates, target counts, required-target count, current reward
   state, and allowed transition before mutation.
4. Perform reward/target writes or outcome resolution atomically.
5. Commit before adding success feedback; roll back and use the standard
   explicit error feedback on database failure.

Use ordinary POST forms and CSRF protection for create, edit, resolve,
outcome, and target-removal operations. Reject foreign or missing records
with the standard 404 response.

## 5. Progress projection

Implement a reward progress helper that accepts the authenticated owner and
the requested rewards, and returns template-ready data. Keep calculations
out of Jinja.

- Use the shared configured `current_date()` helper to determine whether a
  reward is upcoming, active, or past its end date.
- Query check-ins through the target's habit and reward relationships,
  constrained to the reward owner and the target's inclusive date range.
- Aggregate distinct check-in dates by target. Do not filter by current
  habit status; retained check-ins for paused and archived habits count.
- Before progress is snapshotted, project from current check-ins. If
  `resolved_at` is set, project from `completed_days_at_resolution` instead,
  including while the user is deciding between consolation and not obtained.
- Calculate `target_met` as `completed_days >= required_days`.
- Calculate `targets_met` and compare it with `required_target_count`.
- Calculate the consolation suggestion metric as the unweighted mean of
  `min(completed_days / required_days, 1)` across all targets.
- Project target counts, required counts, target status, overall rule status,
  and whether a suggestion should be shown.
- For a resolution POST, recalculate counts inside the transaction, store
  each target's snapshot, and set `earned` or `awaiting_decision`.
- The explicit review action is the only operation that snapshots a completed
  period. Once snapshotted, later check-in corrections do not change target
  counts or reopen the outcome.
- Reject resolve attempts before the first calendar date after `end_date`.
  Reject repeat resolution attempts once `resolved_at` is set. Reject
  outcome submissions unless the reward is awaiting a decision and the
  submitted choice is exactly `consolation` or `not_obtained`.
- Permit target removal from an upcoming reward only if at least one target
  remains. Preserve `all` mode by updating its required count; for `minimum`
  mode, require a valid updated count if the old threshold exceeds the
  remaining targets.
- Reject removal from active or awaiting-decision rewards. After an outcome
  is finalized, allow unlinking the habit by setting `habit_id` to null while
  retaining the target snapshot and immutable result.

The query should avoid loading every check-in in the database. Prefer a
bounded grouped query joining reward targets to check-ins and applying each
target's date range. Use distinct-date aggregation defensively even though
FR-05 enforces a unique `(habit_id, date)` pair.

## 6. Forms and page composition

### Create/edit form

- Render reward description, start date, end date, target rows, and success
  rule with explicit labels and field-level errors.
- Use a server-rendered add-target interaction so users can enter multiple
  targets without JavaScript. Preserve valid entered values when another
  target row is requested.
- Populate habit choices from the signed-in user's retained habits only.
  Existing check-ins count for active, paused, and archived habits.
- Validate the end date, inclusive period length, selected habits, unique
  habits, target day counts, and minimum target count before creating or
  updating any row.
- Allow edits only while the configured current date is before `start_date`.
  Do not mutate active or ended reward criteria.

### Today page and reward pages

- On the existing Today page, render each active reward with its description,
  period, and per-target completed/required counts. Render ended unresolved
  rewards with an explicit review action.
- On `/rewards`, group upcoming, active, awaiting-decision, and finalized
  rewards with text labels.
- On a reward detail page, show target progress, the configured success
  rule, and the 90% consolation suggestion where applicable.
- For an ended reward, render a CSRF-protected review form. Resolving a met
  reward records `earned`; resolving a missed reward snapshots counts and
  shows consolation/not-obtained choices. Keep those choices available if
  the user defers.
- Render finalized outcomes from the saved outcome and per-target snapshot,
  not from mutable current check-ins. Finalized outcomes cannot be reopened.
- For an upcoming reward, provide a target removal action that validates the
  remaining target count and success rule. For a finalized reward, provide
  an unlink action that removes the habit reference but leaves historical
  target data visible as a snapshot.
- Use semantic headings, visible keyboard focus, responsive CSS, and text
  equivalents; no information is conveyed by color alone.

## 7. Validation, empty states, and failures

- No rewards: show an explanatory empty state and create-reward action.
- No target completions: show `0 / required` counts and neutral explanatory
  copy.
- Reject malformed or reversed dates, missing/duplicate targets, zero or
  negative counts, counts greater than the inclusive period length,
  invalid habit IDs, and required-target counts outside `1..number_of_targets`.
- Reject edits after the start date, resolution before the end date, and
  choices after a reward is no longer awaiting a decision.
- Reject target removal while a reward is active or awaiting an outcome.
- Ensure a habit deletion is blocked while any reward target still references
  it; the habit may be deleted after all eligible target links are removed.
- Invalid input re-renders the form with submitted values and field-specific
  errors. Do not partially write a reward or target set.
- A query or database failure must follow the standard application error
  behavior; never replace it with an empty reward list or zero progress.

## 8. Verification

Add focused pytest and Flask test-client coverage for:

- Login, owner isolation, CSRF, create/edit validation, and transaction
  rollback.
- Inclusive date ranges, timezone boundaries, unique completion-day counts,
  and paused/archived retained history.
- Both all-target and minimum-target success rules.
- Upcoming/active/end-date behavior and invalid state transitions.
- Resolution snapshots, explicit review action, earned outcome, deferred
  consolation choice, not-obtained choice, duplicate submissions, later
  check-in corrections, and immutable saved outcome display.
- Upcoming target removal and required-target validation; active and
  awaiting-decision removal denial; finalized unlink preserving history;
  habit-deletion guard before and after unlink.
- The 90% threshold formula at, above, and below the boundary.
- Today-page, list, detail, no-reward, and zero-progress rendering.
- Accessible labels, text status, keyboard forms, and narrow layouts.
- The reward-target deletion guard, allowed removal/unlink paths, and
  preservation of finalized reward snapshots when a habit is deleted.

## 9. Implementation tasks

1. Review and approve the requirement, specification, and design, including
   the reward-aware habit-deletion flow.
2. Add reward and target models, ownership constraints, migration, and
   model registration.
3. Add forms and server-side validation for reward and target creation/edit.
4. Add owner-scoped reward routes and atomic resolution/outcome services.
5. Add bounded check-in progress projections and the 90% suggestion rule.
6. Add reward list/detail templates and the homepage summary.
7. Add responsive/accessibility styling and supportive text.
8. Add model, route, projection, transaction, timezone, target-removal,
   habit-deletion, and template tests.

## 10. Out of scope

Background jobs, external notifications, purchases, payments, external
activity verification, client-side-only forms, public sharing, comparisons,
leaderboards, and deleting a habit while a reward target still references it.
