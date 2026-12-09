# Task — Implement the overall progress dashboard

| Field | Value |
|---|---|
| Type | Functional implementation task |
| Status | Complete |
| Design | [FR-09 design](../design/FR-09-overall-progress-dashboard.md) |
| Specification | [FR-09](../specs/FR-09-overall-progress-dashboard.md) |
| Requirement | [FR-09](../requirements/FR-09-overall-progress-dashboard.md) |

## Objective

Expand the existing authenticated Progress page with a 7/30/90-date activity
overview, trend, consistency view, and per-habit summaries using only the
signed-in user's retained habit and check-in data.

## Prerequisites

- Approval of [FR-09](../requirements/FR-09-overall-progress-dashboard.md),
  its specification, and its design.
- Existing account isolation from
  [FR-01](./FR-01-account-access-and-data-isolation.md).
- Shared calendar and schedule rules from
  [FR-04](./FR-04-set-a-habit-schedule-and-target.md).
- Check-in persistence from
  [FR-05](./FR-05-record-and-correct-check-ins.md).
- Existing recent progress behavior from
  [FR-07](./FR-07-review-progress.md).
- Language and accessibility requirements from
  [NFR-02](./NFR-02-responsive-and-accessible-use.md) and
  [NFR-06](./NFR-06-supportive-progress-language.md).

## Work items

- [x] Parse `period` as one of 7, 30, or 90; default only when absent and use
  the standard 400 response for an unsupported value.
- [x] Generate the inclusive date range using the configured timezone and
  shared date helpers.
- [x] Query only the authenticated user's active, paused, and archived habits
  and check-ins in the selected range/current week.
- [x] Project unique completion totals, daily totals including zeroes,
  active-habit count, per-habit counts/status, and current-week active weekly
  target counts.
- [x] Add summary cards, period selector, date trend, consistency view,
  per-habit breakdown, and a factual optional milestone.
- [x] Keep all-habit completion percentage, streak scoring, and
  schedule-history inference out of the dashboard.
- [x] Add responsive semantic markup and accessible text equivalents without
  introducing a charting dependency.
- [x] Preserve the no-habits/no-completions states and any supported existing
  check-in correction controls.

## Acceptance criteria

1. The default Progress view uses 30 dates; selecting 7, 30, or 90 shows
   exactly that many configured dates ending today.
2. The overview count equals unique owned habit/date check-ins in the
   selected range; each date is represented in the trend, including zeroes.
3. Current active-habit count and current-week weekly-target progress are
   labeled and calculated independently of the selected-period trend.
4. Active, paused, and archived retained history is shown for the owner;
   deleted and other users' data is absent.
5. Empty states are neutral, and the dashboard does not show an unsupported
   overall completion percentage, streak loss, or comparison.
6. Period selection and visualizations work with keyboard and assistive
   technology, do not rely on color alone, and reflow at narrow widths.
7. Unsupported period values use the standard 400 response; query failures
   are not represented as empty success results.

## Verification

Run focused pytest cases for authentication, data isolation, each supported
period, invalid input, timezone/date boundaries, unique counts, zero dates,
habit statuses, weekly targets, milestones, empty states, accessible labels,
and responsive structure.

Verification completed: `pytest -q` (44 passed), Ruff checks, and
`git diff --check`.

## Out of scope

Database migrations, schedule/lifecycle history, all-habit completion rate,
lifetime analytics, streaks, rankings, social comparisons, prediction,
coaching, reminders, and data export.
