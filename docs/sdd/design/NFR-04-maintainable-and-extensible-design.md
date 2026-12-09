# NFR-04 — Maintainable and extensible design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [NFR-04](../specs/NFR-04-maintainable-and-extensible-design.md) |
| Requirement | [NFR-04](../requirements/NFR-04-maintainable-and-extensible-design.md) |
| Related designs | [TECH-STACK](./TECH-STACK.md), [FR-04](./FR-04-set-a-habit-schedule-and-target.md), [FR-05](./FR-05-record-and-correct-check-ins.md), [FR-07](./FR-07-review-progress.md) |

## 1. Design goal

Keep persistence, domain rules, HTTP handling, and presentation separable
enough to test and evolve without adding speculative architecture.

## 2. Boundaries

- Separate account/authentication modules from habit/check-in features.
- Keep SQLAlchemy models in model modules.
- Keep routes responsible for HTTP, authentication, form binding, and
  response selection.
- Put shared schedule, date, lifecycle, and progress rules in small
  independently testable domain helpers/services.
- Keep templates focused on rendering server-prepared data.
- Introduce abstractions only to remove repeated business rules or isolate
  behavior that needs independent tests.

Use the Flask app factory, blueprints, and extension patterns in TECH-STACK.
Do not introduce microservices, plugin frameworks, or a generalized domain
framework.

## 3. Schema evolution and traceability

Update SQLAlchemy models and use Flask-Migrate/Alembic for schema evolution;
never create/alter production tables ad hoc at startup. Test migrations on
isolated SQLite databases and preserve required foreign keys/constraints.

Keep requirement IDs in specs and associate tests with behavior/spec IDs
where practical. When changing a domain rule, identify dependent specs,
helpers, and tests, then update related documentation directly.

## 4. Verification and tasks

Review module ownership for account, habit, lifecycle, schedule, check-in,
and progress behavior. Verify changing template presentation cannot alter
domain calculations. Verify migrations on a clean test database and inspect
new dependencies/abstractions for necessity.

Implementation tasks: establish the small app/module structure; centralize
shared date/schedule rules; add migration conventions and tests; preserve
spec-to-test traceability during feature work.
