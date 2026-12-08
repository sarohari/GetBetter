# FR-07 — Review progress

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | FR-01, FR-03, FR-04, FR-05, FR-08 |

## Requirement

The application shall let a user review completion progress for active habits
over the current week and a recent history period.

## Rationale

Visible progress helps users notice patterns and understand whether their
routine is developing, without requiring complex analytics.

## User outcome

As a user, I can see what I have completed recently and how I am progressing
toward my weekly targets.

## Scope and rules

- Current-week progress follows the Monday-to-Sunday calendar week defined in
  [FR-04](./FR-04-set-a-habit-schedule-and-target.md).
- Weekly-target habits show completed check-ins compared with the target.
- Daily habits show completion status for dates in the selected recent
  history period.
- The initial recent history period is the most recent 7 calendar days,
  including today.
- Archived habits may be included in historical views if their past
  check-ins remain available; deleted habits and check-ins are not available.
- Progress is descriptive and does not assign a grade or penalize a missed
  day.

## Acceptance criteria

1. Given a weekly-target habit, when the user views progress, then the
   completion count and target for the current week are shown.
2. Given a daily habit, when the user views recent history, then each of the
   last 7 calendar dates is represented with its completion status.
3. Given a habit with no check-ins in the period, when the user views its
   history, then the app shows the absence of completions clearly without
   implying corrupted data.
4. Given an archived habit with retained check-ins, when the user views
   history, then the past check-ins can still be reviewed.
5. Given one user's progress, when another account views its own tracker,
   then the first user's progress is not included.

## Out of scope

Advanced charts, lifetime analytics, streak scoring, comparisons, and
recommendations.

## Open questions for review

- Confirm whether seven days is the preferred initial history window or
  whether the first release should show a longer period.
