# MVP technology stack implementation design

| Field | Value |
|---|---|
| Type | Architecture implementation design |
| Status | Ready for task decomposition |
| Specification | [MVP technology stack](../specs/TECH-STACK.md) |
| Related designs | [NFR-01](./NFR-01-lightweight-application.md), [NFR-03](./NFR-03-protect-personal-data.md), [NFR-05](./NFR-05-modest-python-web-hosting.md) |

## 1. Design goal

Translate the approved stack into a minimal application skeleton and
operational conventions. Feature designs refine behavior without replacing
these technology choices.

## 2. Application skeleton

Use the source layout below, adjusting private module boundaries only where
feature design requires:

```text
src/getbetter/
  __init__.py
  config.py
  extensions.py
  models/
  auth/
  habits/
  templates/
  static/css/
  static/js/
tests/
  conftest.py
```

Implement an app factory that loads environment configuration, initializes
extensions, registers blueprints/CLI commands, and configures error handling.
Use Flask-SQLAlchemy and Flask-Migrate with one SQLite database. Initialize
Flask-Login and Flask-WTF/CSRF. Keep templates server-rendered and scripts
optional/local.

## 3. Configuration and data

Use environment-backed settings for `SECRET_KEY`, `DATABASE_PATH`, and
environment mode. Tests use an isolated temporary database. Development may
use `instance/getbetter.sqlite3`; production defaults to the persistent
PythonAnywhere data path. Enable SQLite foreign keys on connection.

Use SQLAlchemy models and Alembic migrations; do not create production
schema ad hoc at startup. Never treat browser storage as data authority.

## 4. Dependencies and operations

Maintain separate production and development dependency manifests. Pin
deployment-compatible versions after confirming the supported Python
runtime. Each dependency needs a documented responsibility. Run under the
host WSGI interface, not the development server. Keep database and secrets
outside source/static storage. Document migration and account-provisioning
commands.

## 5. Implementation tasks

1. Create app factory, configuration, extension registry, and environment
   separation.
2. Add dependency manifests and test/lint configuration for the approved
   stack.
3. Add SQLAlchemy/Migrate setup and SQLite foreign-key handling.
4. Establish template/static directories and base layout.
5. Add WSGI entry point and operator deployment/migration instructions.
6. Verify test isolation, production configuration failure behavior, and
   local WSGI startup.

## 6. Decision boundary

Do not add Node.js, a frontend build system, containers, queues, caches,
external APIs, or a separate database unless an independently reviewed
requirement and architecture change justify it.
