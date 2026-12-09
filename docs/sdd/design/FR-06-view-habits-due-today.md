# FR-06 — View habits due today design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [FR-06](../specs/FR-06-view-habits-due-today.md) |
| Requirement | [FR-06](../requirements/FR-06-view-habits-due-today.md) |
| Related designs | [FR-01](./FR-01-account-access-and-data-isolation.md), [FR-04](./FR-04-set-a-habit-schedule-and-target.md), [FR-05](./FR-05-record-and-correct-check-ins.md), [FR-08](./FR-08-provide-validation-and-feedback.md) |

## 1. Design goal

Render one authenticated server-side tracker view that reflects the current
configured date, active lifecycle state, schedule, and committed check-ins.

## 2. Route and query

Use `GET /` as the primary tracker route (or `/today` if `/` is reserved);
choose one primary route and link consistently. Require Flask-Login.

Query active habits constrained by `current_user.id`. Load relevant
check-ins for today's configured date and current Monday-Sunday week. Build
display state on the server:

- Daily: include every active daily habit and indicate whether today's date
  has a completion.
- Weekly: count distinct dates in the current week; include only when count
  is below target. Show `X of Y completions this week`.
- Paused and archived habits are excluded.

Keep stable ordering (creation order or name) and never query based on
client-submitted owner or habit lists.

## 3. Actions and states

Each included habit row has a text state and exactly the relevant action:
complete today when incomplete, undo today's check-in when complete.
Actions are POST forms with CSRF and use FR-05 transaction behavior. Weekly
habits already complete today may still appear if the weekly target is unmet;
show undo for today's check-in. Met weekly targets are omitted for the rest
of the current week.

## 4. Template and empty states

Use semantic heading/list structure, visible action labels, accessible
status text, keyboard focus, and mobile reflow without horizontal scrolling.
No JavaScript is required.

Distinguish no active habits (include create link) from active habits with no
items due today. Query/render failures must be errors, not empty success
states.

## 5. Verification

Test daily complete/incomplete and undo states; weekly counts, met targets,
week reset, duplicate check-ins, paused/archived exclusion, empty states,
account isolation, signed-out access, query/write failure behavior, and
narrow/keyboard usability.

## 6. Implementation tasks

1. Implement owner-scoped tracker query and date/period calculation reuse.
2. Build server-side daily and weekly state projections.
3. Add tracker template, empty states, and CSRF action forms.
4. Integrate check-in success/error feedback.
5. Add route/client tests for state, boundaries, and isolation.

## 7. Out of scope

Calendar navigation, custom dashboard widgets, notifications, integrations,
analytics, charts, and configurable due rules.
