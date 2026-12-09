# FR-10 — Set personal rewards for habit goals

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P1 — Personal motivation enhancement |
| Status | Approved for implementation |
| Related requirements | FR-01, FR-03, FR-04, FR-05, FR-07, FR-08, NFR-02, NFR-03, NFR-06 |

## Requirement

The application shall let an authenticated user define a personal reward for
meeting measurable habit goals during a chosen date range, review progress
toward those goals, and decide how to record the reward outcome when goals are
missed.

## Rationale

A personally meaningful reward can help users stay motivated to build habits.
Showing partial progress and leaving the final consolation decision to the
user supports motivation without turning a missed goal into an automatic
failure.

## User outcome

As a user, I can set a reward for meeting habit goals over a period, see how
much progress I have made, and choose whether to take a consolation reward or
mark the reward as not obtained if I miss my goals.

## Scope and rules

- A reward has a user-provided description and a custom start and end date.
  Both dates are inclusive and use the application's configured timezone.
- A reward has one or more targets linked to habits tracked by the user. Each
  target specifies a required number of distinct dates with a recorded
  completion during the reward period. For example, a target may require
  exercise on 20 days, high-protein eating on 15 days, or waking before 5 a.m.
  on every date in the selected period.
- A recorded completion counts at most once per habit per calendar date for a
  reward target. The reward feature relies on the user's existing habit
  check-ins; it does not verify the activity independently.
- The user chooses the success rule: every target must be met, or a specified
  minimum number of targets must be met. The minimum must be between one and
  the total number of targets.
- The user cannot change a reward's dates, targets, or success rule after its
  period begins. Changes can be made by creating a reward for a future
  period. The application does not adjust targets automatically for illness,
  travel, pauses, or other exceptions.
- Before a reward period begins, the user may remove a target if at least one
  target remains and the success rule remains valid. If necessary, the
  required target count must be updated in the same change.
- Targets are locked while a reward is active or awaiting an outcome
  decision. After an outcome is finalized, the user may unlink a target's
  habit so it can be deleted. Unlinking preserves the target's name,
  requirement, resolved progress snapshot, and reward outcome as history; it
  does not revise the reward result.
- A habit linked to any reward target cannot be permanently deleted. The
  user must first remove or unlink it from every reward target. Active and
  unresolved rewards must be finalized before a target can be unlinked.
- The homepage shows each active reward, its period, and per-target progress
  toward the required number of completion dates. Progress is presented
  neutrally and does not label missed days as failures.
- At the end of the period:
  - The user explicitly submits a review action. If the selected success
    rule is met, the reward is marked **Earned**.
  - If it is not met, the application snapshots and shows completed and
    required counts for each target, then asks the user to mark the reward
    **Consolation** or **Not obtained**. The user may defer this choice.
  - Once progress is snapshotted, check-in corrections do not change the
    snapshot or reopen the outcome. A finalized outcome remains immutable.
- When a reward misses its success rule, the application may suggest
  **Consolation** if overall target progress is at least 90%. For this
  suggestion, overall target progress is the unweighted average of each
  target's completion percentage, with each target's percentage capped at
  100%. The suggestion does not select an outcome for the user.
- The feature records the user's reward outcome; it does not make purchases,
  issue payments, or share rewards with other people.
- Rewards and their progress are private to the authenticated user. Do not
  add public sharing, leaderboards, social comparisons, grades, or punitive
  streak scoring.

## Acceptance criteria

1. Given an authenticated user, when they create a reward, then they can
   provide a description, inclusive start and end dates, one or more habit
   targets with required completion-day counts, and a success rule.
2. Given a target with a required count of completion days, when the user has
   multiple check-ins for that habit on the same calendar date, then that
   date contributes no more than one completion toward the target.
3. Given an active reward, when the user views the homepage, then the reward
   period and completed/required counts for each target are shown.
4. Given an active reward, when the user attempts to change its period,
   targets, or success rule, then those settings remain unchanged; the user
   can create a separate reward for a future period.
5. Given a reward period that has ended, when the user explicitly submits
   the review action and the success rule is met, then the reward is marked
   **Earned**.
6. Given a reward period that has ended and an unmet success rule, when the
   user submits the review action, then the application snapshots and shows
   each target's completed and required counts and offers **Consolation** and
   **Not obtained** outcomes.
7. Given an unmet success rule and overall target progress of at least 90%,
   when the user reviews the reward, then the application may suggest
   **Consolation** without choosing that outcome automatically.
8. Given an unmet success rule and overall target progress below 90%, when
   the user reviews the reward, then no 90% consolation suggestion is shown.
9. Given the reward or its progress is viewed, when a different user is
   authenticated, then that user cannot access the reward or its data.
10. Given progress is shown or a target is missed, when the application
    presents the information, then its language remains neutral and
    supportive.
11. Given a habit is linked to a reward target, when the user attempts to
    delete it, then deletion is blocked until every target link is removed.
12. Given an upcoming reward, when the user removes a target, then at least
    one target and a valid success rule remain.
13. Given an active or unresolved reward, when the user attempts to remove or
    unlink a target, then the target remains unchanged.
14. Given a finalized reward, when the user unlinks a target's habit, then
    the habit reference is removed while the target and outcome snapshots
    remain unchanged.

## Out of scope

Automatic reward purchases, payments, reward recommendations, third-party
verification of habit completion, exceptions that adjust targets, editing
active reward criteria, public sharing, social comparisons, and leaderboards.
