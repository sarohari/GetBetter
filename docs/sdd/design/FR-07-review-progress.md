# FR-07 — Review progress design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [FR-07](../specs/FR-07-review-progress.md) |
| Requirement | [FR-07](../requirements/FR-07-review-progress.md) |
| Related designs | [FR-01](./FR-01-account-access-and-data-isolation.md), [FR-04](./FR-04-set-a-habit-schedule-and-target.md), [FR-05](./FR-05-record-and-correct-check-ins.md), [FR-09](./FR-09-overall-progress-dashboard.md), [NFR-06](./NFR-06-supportive-progress-language.md) |

## 1. Design goal

Provide a private, read-only progress page with current-week weekly-target
counts and a seven-calendar-date history, including retained archived
history.

## 2. Route and query

Implement authenticated `GET /progress`. Build the current date and
Monday-Sunday period using FR-04's shared configured-timezone helper.
Generate the seven history dates on the server: today and the prior six
calendar dates.

Query only the signed-in user's habits and related check-ins. Include active
habits and archived habits with history; omit deleted records. Paused habits
may be excluded from active progress. Do not accept client date ranges or
account identifiers.

## 3. Progress projection

- Daily: for each of the seven dates, project complete when one check-in
  exists and incomplete otherwise.
- Weekly: count distinct check-in dates in the current week and show count
  against the current target.
- Preserve factual counts even if legacy/edited data exceeds the target.
- Render empty activity as no recorded activity, not an error or failure.
- Do not infer completion from streaks or browser state.

Use a small server-side projection/helper so templates only render prepared
values. This is not a charting/analytics layer.

## 4. Presentation

Show readable date labels and text/accessibility labels for each state.
Use neutral language, semantic headings/lists, responsive reflow, visible
focus, and no color-only encoding. Provide an appropriate create-habit
action when the user has no habits.

## 5. Verification

Test seven date entries including empty dates; weekly distinct counts;
Monday/Sunday reset; archived retained history; deleted omission; no-data
state; owner isolation; timezone boundaries; and accessible labels.

## 6. Implementation tasks

1. Reuse shared period/date utilities and define owner-scoped query.
2. Implement daily/weekly progress projection.
3. Add progress route and Jinja page with neutral empty states.
4. Add tests for date windows, counts, archived history, and isolation.

## 7. Out of scope

Overall dashboard summaries and visualizations are designed separately in
[FR-09](./FR-09-overall-progress-dashboard.md). Lifetime analytics, streaks,
rankings, recommendations, comparisons, and coaching remain out of scope.
