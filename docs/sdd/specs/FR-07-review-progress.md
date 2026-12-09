# FR-07 - Review progress

| Field | Value |
|---|---|
| Type | Functional specification |
| Status | Approved for implementation |
| Implements | [FR-07](../requirements/FR-07-review-progress.md) |
| Related requirements | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md), [FR-03](../requirements/FR-03-manage-a-habit-lifecycle.md), [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md), [FR-05](../requirements/FR-05-record-and-correct-check-ins.md), [FR-08](../requirements/FR-08-provide-validation-and-feedback.md), [FR-09](../requirements/FR-09-overall-progress-dashboard.md), [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md), [NFR-06](../requirements/NFR-06-supportive-progress-language.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | MVP current-week progress and recent habit history |

## 1. Purpose

Define the progress view that presents current-week completions and the most
recent seven calendar dates. The view is read-only except for existing
check-in controls that link back to FR-05.

## 2. Entry and access

- Serve progress at an authenticated route such as `GET /progress`.
- Protect the route with Flask-Login; signed-out requests redirect to sign-in.
- Query only habits and check-ins owned by `current_user.id`.
- Archived habits may appear in history and must retain their past check-ins.
- Deleted habits and check-ins are not displayed.
- Render server-side with Jinja and semantic HTML without requiring JavaScript.

## 3. Recent history period

- The initial period is the current configured calendar date and the
  preceding six dates, always representing seven calendar dates.
- Use the configured timezone and calendar-date rule from FR-04 and FR-05.
- Generate dates in the server, not from browser-provided ranges.
- Represent each date in the period once, including dates with no completion.
- Do not imply missing data is an error or penalize missing dates.

## 4. Daily habit progress

For a daily habit:

- Show one completion status for each of the seven recent dates.
- A date is complete when exactly one check-in exists for that habit and date.
- A date is incomplete when no check-in exists.
- Include the date labels and text or accessible labels for complete and
  incomplete states.
- Paused habits may be omitted from active progress; archived habits may appear
  in history with retained check-ins.

## 5. Weekly habit progress

For a weekly-target habit:

- Display distinct check-in dates from the current Monday-Sunday period.
- Display progress as the count compared with the target, for example
  `2 of 3 completions this week`.
- A unique check-in date counts once; no duplicate row increases progress.
- The count can exceed the target only if legacy or edited data produced
  extra check-ins; display factual count and target without failure language.
- Progress is current until the start of the next Monday in the configured
  timezone.
- Do not show streak scores, grades, rankings, or leaderboards.

## 6. Empty and archived states

- A habit with no check-ins in the period shows that no completions are
  recorded in the period.
- An archived habit with check-ins shows retained history; its archive status
  is not a reason to delete or hide past completions.
- A deleted habit and all of its check-ins are absent.
- Empty progress explains that there is no recorded activity; it must not
  resemble a loading, database, or application-error state.
- If the user has no habits, offer an appropriate link to create one.

## 7. Rendering and language

- Use neutral, concise, supportive language.
- Describe recorded activity factually and do not label missed days, habits,
  or users as failures.
- Do not claim a streak is lost or suggest moral judgment.
- Use text or accessible labels in addition to visual completion styling.
- Reflow for mobile and desktop viewports and preserve visible keyboard focus.

## 8. Verification cases

1. Verify a weekly habit shows the distinct current-week count and target.
2. Verify a duplicate completion on one date does not increase the count.
3. Verify a daily habit represents all seven recent dates and their statuses.
4. Verify a period with no check-ins shows a neutral no-recorded-activity state.
5. Verify an archived habit's retained check-ins appear in history.
6. Verify deleted habits and check-ins do not appear.
7. Verify another account's progress is excluded.
8. Verify current-week progress resets after Sunday and not on a browser timezone.

## 9. Out of scope

Overall dashboard summaries and visualizations are specified separately in
[FR-09](../requirements/FR-09-overall-progress-dashboard.md). Lifetime
analytics, streak scoring, comparisons, leaderboards, recommendations, and
coaching remain out of scope.
