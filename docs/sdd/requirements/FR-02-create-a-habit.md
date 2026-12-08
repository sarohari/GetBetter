# FR-02 — Create a habit

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | FR-01, FR-04, FR-08 |

## Requirement

The application shall let an authenticated user create a habit with a name,
category, and schedule.

## Rationale

Users need to define the small actions they want to build before they can
track them.

## User outcome

As a user, I can add a clearly named habit in a relevant area of my life and
choose when I intend to do it.

## Scope and rules

- The user supplies a habit name and selects one category.
- Initial suggested categories are **Health**, **Fitness**, **Hobbies**, and
  **Social**.
- The user may optionally add a short description.
- A schedule and target are required; their supported forms are defined by
  [FR-04](./FR-04-set-a-habit-schedule-and-target.md).
- A habit belongs to the account that created it.
- The MVP does not require custom categories, images, or icons.

## Acceptance criteria

1. Given an authenticated user, when they provide valid required details and
   save, then the habit appears in their tracker.
2. Given a new habit, when it is saved, then its owner, category, and schedule
   are retained when the user returns later.
3. Given missing or invalid required details, when the user attempts to save,
   then the habit is not created and the user receives actionable feedback.
4. Given an unauthenticated visitor, when they attempt to create a habit, then
   no habit is created.

## Out of scope

Habit templates, duplicate detection, recommendations, and importing habits.

## Open questions for review

- Should the optional description have a strict length limit? A limit can be
  set in the specification after review.
