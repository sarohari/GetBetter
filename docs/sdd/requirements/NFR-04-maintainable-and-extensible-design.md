# NFR-04 — Keep the product maintainable and extensible

| Field | Value |
|---|---|
| Type | Non-functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | FR-02, FR-04, FR-05, FR-07 |

## Requirement

The implementation shall keep core concepts and responsibilities clear so
that future features can be added without coupling product rules to page
presentation.

## Rationale

The MVP is intended to grow. Clear boundaries reduce the cost of adding
features such as reminders, export, or richer progress views later.

## Scope and constraints

- Habit definitions, schedules, and dated check-ins are distinct concepts in
  the application design.
- Schedule and progress rules are not implemented only as presentation-layer
  formatting.
- Requirement identifiers are retained in relevant specifications and
  traceable to tests or implementation components.
- The implementation should follow the selected framework's established
  conventions rather than introduce unnecessary abstractions.

## Acceptance criteria

1. Given the design documentation, a reviewer can identify where habit data,
   schedules, check-ins, and progress calculations are handled.
2. Given a change to visual presentation, the core schedule and progress
   rules can remain unchanged.
3. Given a change to a requirement, the affected specifications and
   verification cases can be identified through requirement references.

## Out of scope

Microservices, plugin systems, or abstractions for hypothetical future
features.
