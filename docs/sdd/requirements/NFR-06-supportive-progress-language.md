# NFR-06 — Use supportive, non-punitive progress language

| Field | Value |
|---|---|
| Type | Non-functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | FR-06, FR-07, FR-08 |

## Requirement

The application shall present habit progress in a neutral and encouraging way
and shall not frame missed days as personal failure.

## Rationale

The app is intended to support sustainable habits across several areas of
life. Punitive streaks or failure messages can discourage users after an
interruption.

## Scope and constraints

- Progress views describe recorded activity and target progress without
  assigning moral judgment or a performance grade.
- A missed day is not described as failure.
- The MVP does not require streaks, loss warnings, leaderboards, or
  competitive comparisons.
- The tone should remain concise and respectful rather than prescriptive.

## Acceptance criteria

1. Given a habit with missed days, when the user views it, then the interface
   does not label the user or habit as a failure.
2. Given incomplete weekly progress, when the user views it, then the
   interface reports progress factually and does not claim that a streak has
   been lost.
3. Given an empty progress period, when it is displayed, then the message is
   neutral and distinguishes no recorded activity from an application error.

## Out of scope

Personalized coaching, behavioral-health claims, and automated motivational
messaging.
