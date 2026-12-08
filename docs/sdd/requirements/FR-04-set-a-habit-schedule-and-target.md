# FR-04 — Set a habit schedule and target

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | FR-02, FR-03, FR-05, FR-06, FR-07 |

## Requirement

The application shall let a user define a habit as either scheduled daily or
tracked against a weekly completion target.

## Rationale

Not every healthy or meaningful routine needs to happen every day. Flexible
weekly targets support goals such as exercising three times a week without
marking the other days as failures.

## User outcome

As a user, I can choose a cadence that matches my intention, such as a daily
routine or a set number of times per week.

## Scope and rules

- **Daily schedule:** the habit is due each calendar day while active.
- **Weekly target:** the user sets a whole-number target of at least one
  completion per calendar week.
- A completion counts toward the week in which its date falls.
- For the MVP, a calendar week is Monday through Sunday.
- A habit can have at most one completion per date; additional attempts on
  the same date do not increase its count.
- Schedule changes apply going forward. Existing check-in dates are retained;
  how historical target calculations respond to schedule edits is to be
  confirmed in the detailed specification.
- The MVP does not include selected weekdays, multiple times per day, or
  custom rolling windows.

## Acceptance criteria

1. Given a user creating or editing a habit, when they select daily, then the
   habit is due on each day it is active.
2. Given a user creating or editing a habit, when they select a weekly target
   and enter a valid whole number, then the target is saved and displayed.
3. Given a target that is missing, zero, negative, fractional, or otherwise
   invalid, when the user saves, then the schedule is not saved and the user
   receives actionable feedback.
4. Given a completion dated Monday through Sunday, when weekly progress is
   calculated, then it is counted in that Monday-to-Sunday week only.
5. Given a completion already recorded for a habit on a date, when another
   completion is submitted for that same habit and date, then the weekly count
   does not increase twice.

## Out of scope

Custom weekdays, multiple daily check-ins, reminders, and time-of-day
scheduling.

## Open questions for review

- Should daily habits also allow skipped/rest days? The current draft treats
  daily habits as due every active calendar day.
