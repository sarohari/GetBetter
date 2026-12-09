# Task — Preserve maintainable application boundaries

| Field | Value |
|---|---|
| Type | Cross-cutting architecture task |
| Status | Ready |
| Design | [NFR-04 design](../design/NFR-04-maintainable-and-extensible-design.md) |
| Specification | [NFR-04](../specs/NFR-04-maintainable-and-extensible-design.md) |
| Requirement | [NFR-04](../requirements/NFR-04-maintainable-and-extensible-design.md) |

## Objective

Keep account, domain, persistence, HTTP, and presentation responsibilities
clear and testable while avoiding speculative abstraction.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- Apply during all feature implementation tasks.

## Work items

- [ ] Keep authentication separate from habit/check-in feature modules.
- [ ] Keep SQLAlchemy models, routes, templates, and domain helpers in their
  intended roles.
- [ ] Centralize repeated schedule, date, lifecycle, and progress rules in
  small testable helpers.
- [ ] Use Flask-Migrate/Alembic for schema changes; do not modify production
  schema during startup.
- [ ] Test migrations against isolated SQLite databases.
- [ ] Preserve requirement/specification references in task and test names
  where practical.
- [ ] Review proposed dependencies and abstractions for direct need.

## Acceptance criteria

1. Business rules are not implemented only in templates or duplicated across
   route handlers.
2. Presentation changes can be made without changing domain calculations.
3. Schema changes have migrations and are verified against a clean test
   database.
4. No microservice, plugin framework, or generalized abstraction is added
   without an approved requirement.
5. Related documentation/tests remain traceable when behavior changes.

## Verification

Review module boundaries, shared rule usage, migrations, and tests during
feature completion. Run migration tests and relevant focused test suites.

## Out of scope

Microservices, plugin systems, middleware ecosystems, and abstractions for
hypothetical future features.
