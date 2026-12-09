# FR-09 — Overall progress dashboard design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Implemented |
| Specification | [FR-09](../specs/FR-09-overall-progress-dashboard.md) |
| Requirement | [FR-09](../requirements/FR-09-overall-progress-dashboard.md) |
| Related designs | [FR-01](./FR-01-account-access-and-data-isolation.md), [FR-04](./FR-04-set-a-habit-schedule-and-target.md), [FR-05](./FR-05-record-and-correct-check-ins.md), [FR-07](./FR-07-review-progress.md), [NFR-02](./NFR-02-responsive-and-accessible-use.md), [NFR-06](./NFR-06-supportive-progress-language.md) |

## 1. Design goal

Extend the existing Progress route and page into a visual overview of recent
activity while retaining FR-07's date-level status and existing correction
flows where practical. Do not add analytics infrastructure, client-side
charting dependencies, or a database migration.

## 2. Route and period handling

- Keep the authenticated `GET /progress` route.
- Parse the optional `period` query parameter strictly against `{7, 30, 90}`.
- Use 30 when the parameter is absent; return the existing 400 response for an
  unsupported supplied value.
- Call the shared `current_date()`, `current_week()`, and
  `recent_dates(days=period, today=today)` helpers. Do not derive dates in the
  browser.
- Continue owner-scoping habit/check-in queries with `current_user.id`.
- Include active, paused, and archived habits for history; derive active
  habit count from status `active`. Deleted records are excluded by ownership
  and referential integrity.

## 3. Server-side projection

Build the selected date range and current week once. Fetch check-ins for the
owned habit IDs from the earlier of the selected period start and current
week start through today. A selected period always includes today, so this
range covers both views. Keep queries bounded by those dates.

Project template-ready values in the route or a small existing-module helper:

- Selected period and its dates.
- Unique total completions for the selected period.
- Current active-habit count.
- Daily completion totals for every selected date, including zeroes.
- Per-habit daily status and selected-period completion count for active,
  paused, and archived habits.
- Per-habit current-week distinct completion count.
- Current-week aggregate count and target summed only over active
  weekly-target habits.
- Optional factual milestone text derived from these projections.

Use sets or keyed dictionaries for `(habit_id, date)` and date counts so each
completion is counted once. Keep template logic presentational. Do not
calculate overall completion percentages or infer historical due dates from
current lifecycle or schedule state.

## 4. Page composition

1. Header: Progress title, short supportive subtitle, and a 7/30/90-date
   period selector showing its current value.
2. Summary row: completion count for the selected period; active habit count;
   current-week weekly-target progress, omitted or marked not applicable when
   there are no active weekly-target habits.
3. Completion trend: date-ordered bars or equivalent CSS/HTML visualization
   using daily completion totals, including zero activity. Each value has a
   text label or accessible name.
4. Consistency view: a compact calendar/date grid for the selected dates with
   explicit date and completion count/status. Use shape/text as well as color.
5. Habit breakdown: per-habit count for the selected period, daily date
   states, and current-week target detail for weekly habits. Keep archived
   status visible and historical data readable.
6. Milestone: optionally show a concise factual selected-period count or
   current-week target achievement; do not show streak-loss language,
   rankings, grades, or comparisons.

Use semantic headings, lists, forms/links, keyboard focus styling, and
responsive CSS. Retain the application's accessible text treatment and
existing neutral empty states. Avoid horizontal overflow on mobile.

## 5. Error and empty behavior

- An invalid period returns the established 400 page with no partial result.
- No habits shows the create-habit empty state.
- Habits with no completions show zero values and a neutral no-recorded-
  activity message; the date visualizations remain complete for the period.
- No active weekly-target habits must not render a misleading zero-target
  visualization.
- Do not catch query errors to render empty success content.

## 6. Verification

Test route authentication and ownership, valid/default/invalid periods,
inclusive date ranges, zero-date visualization, unique aggregate counts,
active/paused/archived handling, current-week active weekly targets,
milestone conditions, no-data states, timezone boundaries, accessible text,
and responsive structure.

## 7. Implementation tasks

1. Add strict period parsing and selected-period date generation.
2. Extend owner-scoped progress queries and server-side projections.
3. Compose the summary, trend, consistency, habit breakdown, and optional
   milestone in the Progress template.
4. Add scoped responsive and accessible styling without a new chart package.
5. Add route, projection, template, accessibility, and boundary tests.

## 8. Out of scope

Schema changes, historical lifecycle/schedule snapshots, completion-rate
denominators, lifetime analytics, streak calculations, social comparison,
leaderboards, prediction, coaching, and export.
