# Task — Establish the MVP technology stack foundation

| Field | Value |
|---|---|
| Type | Architecture implementation task |
| Status | Ready |
| Design | [MVP technology stack](../design/TECH-STACK.md) |
| Specification | [MVP technology stack](../specs/TECH-STACK.md) |

## Objective

Create the minimal Flask application foundation on the approved stack, with
isolated test configuration, SQLite persistence, migrations, and a WSGI entry
point.

## Prerequisites

- None. This is the foundation task and should be completed before feature
  implementation tasks.

## Work items

- [ ] Create the application factory and environment-backed configuration.
- [ ] Initialize Flask-SQLAlchemy, Flask-Migrate, Flask-Login, and
  Flask-WTF/CSRF through shared extension setup.
- [ ] Configure SQLite connections to enable foreign-key enforcement.
- [ ] Establish `src/hitchstep/`, templates/static paths, and an isolated
  pytest fixture using a temporary database.
- [ ] Add production and development dependency manifests with only
  approved, purpose-documented packages.
- [ ] Add the host-compatible WSGI entry point.
- [ ] Document development, test, migration, and production configuration
  without committing secret values or a database file.

## Acceptance criteria

1. The application can be created through the factory in test and
   development configurations.
2. Tests cannot connect to or alter a development/production database.
3. SQLite foreign keys are enabled for application connections.
4. Schema changes use Flask-Migrate/Alembic; application startup does not
   create or migrate production tables ad hoc.
5. The WSGI entry point imports the application without starting Flask's
   development server.
6. Every runtime dependency has an approved documented purpose.

## Verification

Run the smallest available pytest and Ruff checks. Create a test app using a
temporary database, verify its configured database path is isolated, and
verify the WSGI entry point imports successfully.

## Out of scope

Feature-specific models/routes, containers, Node.js/build tooling, background
workers, caches, external services, and production deployment execution.
