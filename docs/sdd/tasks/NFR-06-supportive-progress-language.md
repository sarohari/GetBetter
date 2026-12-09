# Task — Apply supportive progress language

| Field | Value |
|---|---|
| Type | Cross-cutting content/UI task |
| Status | Ready |
| Design | [NFR-06 design](../design/NFR-06-supportive-progress-language.md) |
| Specification | [NFR-06](../specs/NFR-06-supportive-progress-language.md) |
| Requirement | [NFR-06](../requirements/NFR-06-supportive-progress-language.md) |

## Objective

Ensure tracker, progress, empty-state, and feedback copy reports activity
factually without judgment, punishment, or competitive framing.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- Apply alongside due-today, progress, and feedback implementation.

## Work items

- [ ] Use factual completion and incompletion wording.
- [ ] Report weekly progress as `X of Y completions this week` or equivalent.
- [ ] Describe empty periods as no recorded activity, not as failure.
- [ ] Avoid failure/weak/perfect/behind language, streak-loss warnings,
  rankings, and comparisons.
- [ ] Keep status text visible and available to assistive technology; do not
  rely on color.
- [ ] Review templates and feedback copy in context for punitive phrasing.

## Acceptance criteria

1. Daily history, weekly progress, and empty states use factual, neutral copy.
2. No core UI labels a user/habit as failure or suggests moral judgment.
3. No streak-loss, leaderboard, ranking, or loss-warning language is added.
4. Status remains understandable without color.

## Verification

Review due-today, progress, empty-state, validation, and success copy. Search
for known punitive terms and manually review matches and surrounding text.

## Out of scope

Personalized coaching, automated motivational messaging, streaks, loss
warnings, and behavioral-health claims.
