# FR-10 — Personal rewards for habit goals

| Field | Value |
|---|---|
| Type | Functional specification |
| Status | Approved for implementation |
| Implements | [FR-10](../requirements/FR-10-personal-rewards.md) |
| Related requirements | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md), [FR-03](../requirements/FR-03-manage-a-habit-lifecycle.md), [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md), [FR-05](../requirements/FR-05-record-and-correct-check-ins.md), [FR-07](../requirements/FR-07-review-progress.md), [FR-08](../requirements/FR-08-provide-validation-and-feedback.md), [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md), [NFR-03](../requirements/NFR-03-protect-personal-data.md), [NFR-06](../requirements/NFR-06-supportive-progress-language.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | Private reward goals, date-based habit targets, progress, and user-selected outcome |

## 1. Purpose

Specify the authenticated reward-goal flow: define habit completion targets
for an inclusive date range, show progress on the homepage, and resolve a
completed period as earned or, when targets are missed, as consolation or not
obtained.

The feature uses existing habit check-ins as its source of truth. It does not
verify activities, purchase rewards, or add public or competitive features.

## 2. Entry, access, and routes

- Protect all reward pages and state-changing operations with Flask-Login.
- Resolve every reward using both its ID and `current_user.id`. Resolve each
  selected habit through the same owner constraint; never trust an owner ID
  submitted by a form.
- Return the standard not-found response for a missing or foreign reward or
  habit.
- Use server-rendered Jinja pages and ordinary HTML forms. State-changing
  requests use POST and Flask-WTF CSRF protection.
- Extend the authenticated homepage with a reward summary and links into
  reward management. Provide a dedicated reward list/create experience for
  users who want to add or review rewards.

| Operation | Proposed route | Method | Result |
|---|---|---|---|
| List rewards | `/rewards` | `GET` | Show upcoming, active, and unresolved/decided rewards owned by the user |
| Create reward | `/rewards/new` | `GET`, `POST` | Render and validate reward details and habit targets |
| Edit upcoming reward | `/rewards/<reward_id>/edit` | `GET`, `POST` | Edit a reward before its start date |
| View/review reward | `/rewards/<reward_id>` | `GET` | Show target progress and, after the end date, outcome actions |
| Resolve completed period | `/rewards/<reward_id>/resolve` | `POST` | Snapshot final target counts; mark earned or await user decision |
| Choose missed-goal outcome | `/rewards/<reward_id>/outcome` | `POST` | Save consolation or not obtained for an unresolved missed-goal reward |
| Remove/unlink target | `/rewards/<reward_id>/targets/<target_id>/remove` | `POST` | Remove an upcoming target or unlink a finalized target while retaining its history |

Route names are proposed conventions. Access control, methods, validation,
and outcome behavior are normative; URL organization may follow the final
blueprint structure.

## 3. Reward and target rules

- A reward contains a description, inclusive start and end dates, one or more
  targets, and a required number of targets that must be met.
- A target contains a selected habit and a positive required number of
  completion dates. The required count cannot exceed the number of dates in
  the reward period.
- Choosing every target is represented by requiring the total number of
  targets. The other supported choice is a minimum target count from one
  through the total number of targets.
- The end date must be on or after the start date. Parse and compare dates as
  calendar dates using the configured application timezone; do not use
  browser timestamps to determine a period boundary.
- A reward may be created for a future or current period. Its dates, targets,
  and success rule may be edited only before its start date. Once the period
  begins, those values are immutable.
- Before a reward starts, a target may be removed only if at least one target
  remains and the required-target count remains valid. Update the count in
  the same transaction when necessary; preserve the all-target rule when it
  was selected.
- Targets are locked while a reward is active or awaiting the user's outcome
  choice. A target can be removed or unlinked only from an upcoming reward or
  after a reward outcome is finalized.
- Removing a target from an upcoming reward deletes that target criterion.
  Unlinking a target from a finalized reward clears its habit reference but
  preserves the target's habit-name snapshot, required count, resolved
  progress, and reward outcome. Display it as historical result data, not as
  a live criterion.
- A habit linked to any reward target cannot be deleted. Its user must first
  remove or unlink it from every reward. Active and awaiting-decision
  rewards must be finalized before a target can be unlinked.
- Multiple rewards may overlap; each reward evaluates its own targets
  independently.

## 4. Progress calculation and resolution

For each target, count distinct `CheckIn.date` values for the linked habit
within the inclusive reward dates. Query only check-ins whose habit belongs
to the authenticated user. Existing uniqueness on `(habit_id, date)` is
expected; use distinct-date aggregation defensively. Retained check-ins count
even if the habit is now paused or archived.

Project these values server-side:

- Required and completed date counts for each target.
- Whether each target is met.
- Number of targets met and configured minimum required.
- Overall target progress for the consolation suggestion:
  `100 * mean(min(completed_dates / required_dates, 1))`.
- Whether the configured success rule is met.

Do not calculate counts in Jinja or treat unrecorded dates as verified
failures. A target's displayed completion count may exceed its requirement;
its contribution to overall target progress is capped at 100%.

The period is eligible for resolution on the first configured calendar date
after its inclusive end date. The user explicitly submits a POST resolution
action; this avoids state changes on a GET and avoids requiring a background
worker:

1. Recalculate and snapshot each target's completed count in one transaction.
2. If the configured success rule is met, persist the outcome as `earned`.
3. Otherwise, persist an awaiting-decision state and show the per-target
   shortfall. The user may then choose `consolation` or `not_obtained`.
4. Persist the user's selected outcome and finalization timestamp. Reject
   duplicate or invalid outcome submissions without changing the saved
   result.

Once progress is snapshotted, show the saved target-count snapshot and do not
silently recalculate it when later check-ins are corrected. Once the outcome
is finalized, it is immutable and cannot be reopened. Unlinking a finalized
target's habit does not change its saved result.

When an unmet reward has overall target progress of at least 90%, show a
neutral consolation suggestion. The suggestion never selects an outcome.
Below 90%, do not show that suggestion.

## 5. Homepage and reward pages

- The homepage shows a concise summary for upcoming and active rewards,
  including the reward description, period, and completed/required counts for
  each target.
- An ended but unresolved reward is visibly identified and provides a
  keyboard-accessible action to review its outcome.
- A resolved reward shows its outcome and saved target counts.
- The reward list groups or labels upcoming, active, awaiting-decision, and
  resolved rewards so the state is understandable without relying on color.
- Forms provide field-specific validation for dates, selected habits,
  completion-day counts, and the required-target count. Preserve submitted
  values on validation errors.
- Use semantic headings, explicit labels, visible keyboard focus, and
  responsive layouts. Use neutral, supportive copy and avoid failure grades,
  pressure language, and guilt.

## 6. Persistence and errors

- Persist rewards, targets, and final outcomes in SQLAlchemy models with an
  Alembic migration. Use foreign keys and constraints for required fields,
  valid outcome values, and target-count bounds where supported.
- Create or update a reward and its targets atomically. Resolve a completed
  reward and its per-target count snapshot atomically.
- Commit before showing success feedback. Roll back on database errors and
  show the application's standard explicit failure feedback; do not render
  empty success data on query failures.
- State-changing forms require valid CSRF tokens. No browser storage is a
  source of truth.

## 7. Empty and invalid states

- With no rewards, show an explanatory empty state and a create-reward action.
- A reward with no recorded completions shows zero completed dates and clear
  required counts.
- A reward cannot be resolved before the day after its end date.
- Reject malformed or reversed date ranges, zero/negative target counts,
  counts longer than the period, missing targets, invalid target IDs,
  success thresholds outside `1..target_count`, and invalid outcome values.
- A validation, authorization, CSRF, or persistence failure must not
  partially create, update, resolve, or finalize a reward.

## 8. Verification cases

1. Verify signed-out access redirects to sign-in and reward queries and
   mutations are owner-scoped.
2. Verify reward creation with multiple targets, inclusive dates, and both
   all-target and minimum-target success rules.
3. Verify invalid dates, target counts, habit ownership, empty targets, and
   success thresholds are rejected without persistence.
4. Verify each target counts distinct owned check-in dates within its date
   range and excludes dates outside the range.
5. Verify paused and archived habits' retained check-ins count.
6. Verify progress projections, per-target completion, target success, and
   the configured reward success rule.
7. Verify overlapping rewards calculate independently.
8. Verify a current or future reward cannot be resolved, and an ended reward
   can be resolved exactly once.
9. Verify resolution snapshots target counts and deterministically sets
   `earned` or awaits user choice.
10. Verify an awaiting reward offers only consolation and not obtained,
     allows deferral, and persists one valid choice; later check-in
     corrections do not change the snapshot or reopen the outcome.
11. Verify upcoming-target removal preserves at least one target and a valid
     success rule; active and awaiting-decision target removal is rejected.
12. Verify unlinking a finalized target preserves its name, counts, and
     outcome snapshot, and that habit deletion is blocked until every
     applicable target link is removed.
13. Verify the 90% suggestion at and above threshold and its absence below
    threshold; the suggestion never changes the outcome.
14. Verify homepage and list states for empty, upcoming, active, unresolved,
    and resolved rewards.
15. Verify invalid CSRF, foreign records, duplicate submissions, and
    simulated database failures do not produce partial writes or
    success-shaped feedback.
16. Verify text alternatives, keyboard operation, supportive language, and
    narrow viewport layout.

## 9. Decisions captured from review

- **Habit deletion:** Block deletion while any reward target references the
  habit. Upcoming criteria can be edited to remove the target; active or
  awaiting-decision criteria are locked until the reward is finalized.
  Finalized targets can be unlinked while retaining their historical
  snapshot.
- **Finalized outcomes:** Resolution progress is snapshotted, and a finalized
  outcome is immutable. Later check-in corrections do not reopen or alter it.
- **Resolution interaction:** An explicit POST action after the end date
  marks a met reward earned or snapshots a missed reward and presents the
  consolation/not-obtained choice.

## 10. Out of scope

Automatic purchases or payments, third-party activity verification,
automatically adjusted targets, custom exception days, edits after a reward
period starts, public sharing, social comparisons, leaderboards, and
recommendations for what reward to choose.
