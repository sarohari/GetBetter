# Task — Implement progress and recent history

| Field | Value |
|---|---|
| Type | Functional implementation task |
| Status | Ready |
| Design | [FR-07 design](../design/FR-07-review-progress.md) |
| Specification | [FR-07](../specs/FR-07-review-progress.md) |
| Requirement | [FR-07](../requirements/FR-07-review-progress.md) |

## Objective

Implement a private progress page with current-week counts and a seven-date
history, including retained archived history.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- [FR-01 account access](./FR-01-account-access-and-data-isolation.md)
- Schedule and calendar helpers from
  [FR-04](./FR-04-set-a-habit-schedule-and-target.md)
- Check-in persistence from [FR-05](./FR-05-record-and-correct-check-ins.md)
- Language conventions from
  [NFR-06](./NFR-06-supportive-progress-language.md)

## Work items

- [ ] Implement authenticated `GET /progress`.
- [ ] Generate today and six preceding dates using the configured timezone.
- [ ] Query the signed-in user's retained habits/check-ins only.
- [ ] Project daily status for each date and weekly distinct count/target.
- [ ] Include retained archived check-in history; omit deleted records.
- [ ] Add neutral empty states and semantic, responsive text-based status.
- [ ] Keep calculations in server-side helpers, not templates or browser code.

## Acceptance criteria

1. Daily habits represent exactly seven calendar dates with explicit
   complete/incomplete status.
2. Weekly habits show distinct current-week completions against target.
3. Archived check-ins remain visible; deleted data and other users' data do
   not appear.
4. Empty activity is clearly distinguished from error.
5. Progress uses supportive factual wording and works with keyboard and at
   narrow widths.

## Verification

Test seven-date window, daily states, weekly count and week reset, duplicate
dates, archived/deleted behavior, empty period, timezone boundaries, and
account isolation.

## Out of scope

Overall dashboard summaries and visualizations are covered separately by
[FR-09](./FR-09-overall-progress-dashboard.md). Lifetime analytics, streaks,
rankings, comparisons, recommendations, and coaching remain out of scope.
