# FR-09 — Overall progress dashboard

| Field | Value |
|---|---|
| Type | Functional specification |
| Status | Approved for implementation |
| Implements | [FR-09](../requirements/FR-09-overall-progress-dashboard.md) |
| Extends | [FR-07](../requirements/FR-07-review-progress.md) |
| Related requirements | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md), [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md), [FR-05](../requirements/FR-05-record-and-correct-check-ins.md), [FR-08](../requirements/FR-08-provide-validation-and-feedback.md), [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md), [NFR-03](../requirements/NFR-03-protect-personal-data.md), [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md), [NFR-06](../requirements/NFR-06-supportive-progress-language.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | Authenticated recent-period overview and visual history |

## 1. Purpose

Specify the overall progress dashboard that extends FR-07's per-habit recent
history with aggregate activity, a date trend, a consistency view, a period
selector, and habit summaries. The dashboard is read-only except for any
existing FR-05 correction controls that remain available in the habit
history.

## 2. Entry, access, and period selection

- Serve the dashboard at the authenticated `GET /progress` route.
- Protect the route with Flask-Login and query only records owned by
  `current_user.id`.
- Accept `period` values `7`, `30`, and `90` in the query string. If omitted,
  use `30`. Reject any other supplied value with the standard 400 response.
- Generate dates on the server using the configured timezone. The selected
  period is inclusive of today and the preceding `period - 1` calendar dates.
- Preserve the selected period in links or form submissions and mark it as
  the current selection in the page.
- Include active, paused, and archived owned habits in historical breakdowns;
  include the current active-habit count separately. Deleted habits and their
  check-ins are absent.
- Do not accept an owner identifier or client-provided date range.

## 3. Data projection and metrics

Load the selected user's habits and check-ins covering the selected period
and current Monday-Sunday week, using the shared calendar utilities from
FR-04. Prepare presentation data on the server; templates must not calculate
counts or date ranges.

Project these values:

- `completion_count`: count of unique `(habit_id, date)` records in the
  selected period.
- `active_habit_count`: number of the user's habits whose current status is
  `active`.
- `daily_totals`: for each selected date, the number of unique habit
  completions on that date, including zero.
- Per-habit selected-period completion counts and daily completion states.
- For active weekly-target habits only, current-week distinct completion
  counts and current targets. An aggregate may sum those counts and targets,
  but must be titled as current-week weekly-target progress.
- A milestone may be derived from a factual count in the selected period
  (for example, ten completions in this period) or a current-week weekly
  target met. Do not persist milestone state or imply streaks.

Count one completion per unique habit/date. Use database uniqueness from
FR-04/FR-05 and retain distinct-date aggregation as a defensive measure.

Do not calculate a selected-period or lifetime completion percentage across
daily and weekly schedules. The current model does not preserve historical
paused intervals or schedule/target changes, so it cannot establish a
trustworthy number of due opportunities for all dates.

## 4. Visualizations and interaction

- Overview cards show selected-period completion count, current active-habit
  count, and current-week weekly-target progress when applicable.
- A trend chart represents each selected calendar date and its completion
  count. Dates with no completions remain present at zero.
- A consistency view represents each date in the selected period, with
  accessible date and count/status text. It may use intensity to aid scanning,
  but color alone must not convey the value.
- A habit breakdown presents each retained habit's selected-period count.
  Active weekly-target habits additionally show current-week progress against
  the current target.
- Optional milestone copy is factual, supportive, and limited to milestones
  supported by the projected data. It does not show penalties, loss warnings,
  grades, ranks, or comparisons.
- The visualizations must include text or an equivalent accessible data
  representation and remain understandable without color.
- Use semantic headings and controls, preserve visible keyboard focus, and
  reflow without ordinary-content horizontal scrolling on narrow viewports.
- No client-side JavaScript or third-party chart package is required. Prefer
  server-rendered semantic HTML and CSS-compatible visual primitives to keep
  the application lightweight.

## 5. Empty and invalid states

- With no habits, show an explanatory empty state and a create-habit action.
- With habits but no check-ins in the selected period, show zero values,
  render all dates as zero activity, and explain the state neutrally.
- If no active weekly-target habits exist, omit or clearly mark the weekly
  target summary as not applicable; do not imply a zero target.
- An unsupported `period` value returns the standard 400 page and does not
  query or mutate progress data.
- Data access failures must use the application's standard error behavior;
  do not replace failures with success-shaped empty metrics.

## 6. Verification cases

1. Verify signed-out access redirects to sign-in and authenticated queries
   are owner-scoped.
2. Verify omitted `period` selects 30 dates and the accepted values select
   exactly 7, 30, and 90 dates, including today.
3. Verify unsupported period values return the standard 400 response.
4. Verify unique selected-period totals and per-date totals, including dates
   with zero completions.
5. Verify the current active-habit count is independent of historical
   active, paused, and archived habit rows.
6. Verify active weekly-target summaries use distinct current-week dates and
   current targets, and are clearly labeled.
7. Verify paused and archived retained history appears, while deleted and
   other-user records do not.
8. Verify no-habit, no-check-in, and no-weekly-target states are distinct and
   use neutral explanatory text.
9. Verify optional milestone conditions are factual and do not produce
   streak-loss or comparison language.
10. Verify all date boundaries use the configured timezone, including
    Monday-Sunday current-week calculations.
11. Verify period controls and visualizations have accessible text, keyboard
    focus, and mobile reflow; completion meaning is not color-only.

## 7. Out of scope

Lifetime analytics, schedule-history persistence, all-habit completion rates,
streak scoring, social comparison, leaderboards, prediction, coaching,
reminders, and export.
