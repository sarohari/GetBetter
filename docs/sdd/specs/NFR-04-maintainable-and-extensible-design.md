# NFR-04 - Keep the product maintainable and extensible

| Field | Value |
|---|---|
| Type | Non-functional specification |
| Status | Approved for implementation |
| Implements | [NFR-04](../requirements/NFR-04-maintainable-and-extensible-design.md) |
| Related requirements | [FR-02](../requirements/FR-02-create-a-habit.md), [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md), [FR-05](../requirements/FR-05-record-and-correct-check-ins.md), [FR-07](../requirements/FR-07-review-progress.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | Domain boundaries, Flask structure, migrations, and traceability |

## 1. Purpose

Keep habit definitions, lifecycle state, schedules, dated completions,
progress calculations, and presentation responsibilities clear enough to
change independently.

## 2. Application boundaries

- Keep account/authentication code separate from habit and check-in domain code.
- Keep SQLAlchemy models for Account, Habit, and CheckIn in model modules.
- Keep Flask routes and templates responsible for HTTP and presentation.
- Place schedule and progress rules in reusable domain or service functions,
  not template-only logic.
- Keep check-in date uniqueness and future-date validation independent of UI
  state.

## 3. Framework conventions

- Use a Flask app factory, Flask-SQLAlchemy, Flask-Migrate, Flask-Login,
  Flask-WTF, Jinja, and the structure in `TECH-STACK.md`.
- Avoid microservices and plugin frameworks for MVP features.
- Use standard Flask extensions and established blueprint patterns without
  unnecessary abstractions.
- Add domain helpers only when they remove duplicated business rules or make
  validation/progress behavior independently testable.

## 4. Schema changes

- Change SQLAlchemy models and introduce schema changes through
  Flask-Migrate/Alembic migrations.
- Do not rely on ad hoc table creation during application startup.
- Preserve foreign keys and constraints when adding lifecycle or check-in
  fields.
- Test migrations against isolated SQLite databases.

## 5. Traceability

- Retain requirement identifiers in SDD specifications and implementation
  reviews.
- Link verification cases to requirement acceptance criteria where practical.
- Group tests by requirement or workflow, such as FR-04 schedule tests and
  FR-07 progress tests.
- Update directly affected specs and test names when requirements change.

## 6. Verification

1. Review documentation and locate habit data, schedule, lifecycle,
   check-in, and progress responsibilities.
2. Change template presentation only and verify core schedule/progress rules
   remain unchanged.
3. Change or add a requirement and identify the affected specs and test cases
   through explicit references.
4. Review dependency and module structure and verify no unnecessary
   abstraction or framework substitution was introduced.

## 7. Out of scope

Microservices, plugin systems, middleware ecosystems, and abstractions for
hypothetical future features.
