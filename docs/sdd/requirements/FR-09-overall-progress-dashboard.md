# FR-09 — View an overall progress dashboard

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P1 — Progress dashboard enhancement |
| Status | Approved for implementation |
| Related requirements | FR-01, FR-04, FR-05, FR-07, FR-08, NFR-02, NFR-03, NFR-05, NFR-06 |

## Requirement

The application shall provide an authenticated progress dashboard that
summarizes a user's recorded habit activity across a selectable recent period
and presents that activity in clear, supportive visualizations.

## Rationale

A summary view helps users recognize patterns and see progress across habits,
instead of reviewing each check-in separately.

## User outcome

As a user, I can understand my recent overall activity, see how it changes
over time, and review progress for each habit without comparing myself with
other people.

## Scope and rules

- The user can select a recent period of 7, 30, or 90 calendar dates,
  including the configured current date. The initial selection is 30 dates.
- The overview reports the number of unique habit/date completions in the
  selected period and the number of habits currently active.
- The overview may summarize progress toward current-week targets for active
  weekly-target habits. It must label that metric as current-week progress.
- A trend visualization shows recorded completion counts by calendar date in
  the selected period.
- A consistency visualization represents dates with and without recorded
  completions. It must not imply that a date with no completion is a failure.
- A habit breakdown shows selected-period completion counts for retained
  habits. Weekly-target habits also show their current-week count and target.
- Active, paused, and archived habits may appear when they have retained
  history. Deleted habits and their check-ins are unavailable.
- A milestone may celebrate a factual count of completions in the selected
  period or a current-week target met. Milestones are optional, non-comparative,
  and must not depend on streak-loss or failure language.
- The dashboard is private to the authenticated user and uses the configured
  application timezone for date boundaries.
- Progress numbers describe recorded activity. Do not show a single overall
  completion percentage across all habit types: historical pauses and past
  schedule/target changes are not currently recorded well enough to calculate
  a reliable due-opportunity denominator.
- Do not add leaderboards, social comparisons, grades, or punitive streak
  scoring.

## Acceptance criteria

1. Given a signed-in user, when the user opens Progress, then a 30-date
   overview is shown with unique completion count, active-habit count, a
   completion trend, a date consistency view, and a habit breakdown.
2. Given a user selects 7, 30, or 90 dates, when the dashboard reloads, then
   every period-dependent count and visualization uses exactly that many
   configured calendar dates ending today.
3. Given dates with and without check-ins, when the trend and consistency
   views are displayed, then both recorded counts and zero-completion dates
   are represented without labeling zeroes as failures.
4. Given active weekly-target habits, when the current-week summary is shown,
   then distinct completion dates are compared with the current targets and
   the summary is explicitly identified as current-week progress.
5. Given retained check-ins for active, paused, or archived habits, when the
   user views the dashboard, then those records appear only in that user's
   trend and habit breakdown; deleted records and other users' data do not.
6. Given a period or habit with no recorded completions, when the user views
   the dashboard, then the absence of activity is explained neutrally and
   visualizations remain understandable.
7. Given a narrow viewport or keyboard-only input, when the dashboard is
   used, then its selector, summaries, and visualizations remain operable and
   their meaning is available without relying on color alone.
8. Given an account with insufficient data for an optional milestone, when the
   dashboard is shown, then no misleading milestone or all-habit completion
   percentage is presented.

## Out of scope

Lifetime analytics, schedule-history persistence, a rate calculated from
historical due opportunities, streak scoring, social comparisons,
leaderboards, predictions, coaching, and data export.
