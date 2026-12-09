# NFR-06 - Use supportive, non-punitive progress language

| Field | Value |
|---|---|
| Type | Non-functional specification |
| Status | Approved for implementation |
| Implements | [NFR-06](../requirements/NFR-06-supportive-progress-language.md) |
| Related requirements | [FR-06](../requirements/FR-06-view-habits-due-today.md), [FR-07](../requirements/FR-07-review-progress.md), [FR-08](../requirements/FR-08-provide-validation-and-feedback.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | Progress wording, missed-date handling, and empty progress states |

## 1. Purpose

Define concise, factual, and respectful wording for due-today and progress
views without assigning failure or grade language.

## 2. Language rules

- Describe completed and incomplete activity factually.
- Report weekly progress as `X of Y completions this week` or equivalent plain
  language.
- Describe missed dates as not recorded or incomplete, not as failures.
- Do not label a habit or user as successful, unsuccessful, weak, or perfect.
- Do not claim that a streak is lost.
- Do not add leaderboards, rankings, loss warnings, or competitive comparisons.
- Keep empty progress concise and neutral.

## 3. Examples

Acceptable:

- `1 of 3 completions this week`
- `No completions recorded in the last 7 days`
- `Not complete today`

Avoid:

- `You failed`
- `Your streak is lost`
- `Missed day - poor performance`
- `Only 1 of 3; you are behind`

## 4. Accessibility

Progress text remains visible and readable and is not communicated by color
alone. Neutral language can accompany visual completion states without
replacing them.

## 5. Verification

1. Review daily history with missed dates and verify no failure or moral
   judgment language is used.
2. Review incomplete weekly progress and verify factual count and target text.
3. Review an empty period and verify no-recorded-activity wording is
   distinguishable from an application error.
4. Search progress and due-today templates for punitive terms such as failure,
   lost streak, weak, poor, or behind.

## 6. Out of scope

Personalized coaching, behavioral-health claims, automated motivational
messaging, streaks, and loss warnings.
