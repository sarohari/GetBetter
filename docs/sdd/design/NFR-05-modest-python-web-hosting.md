# NFR-05 — Modest Python web hosting design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [NFR-05](../specs/NFR-05-modest-python-web-hosting.md) |
| Requirement | [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md) |
| Related designs | [NFR-01](./NFR-01-lightweight-application.md), [NFR-03](./NFR-03-protect-personal-data.md), [TECH-STACK](./TECH-STACK.md) |

## 1. Design goal

Make the application deployable as a conventional WSGI Flask service using
one persistent SQLite database on the hosting account.

## 2. Runtime and persistent storage

Run through the host's supported WSGI entry point, never Flask's development
server in production. Keep one SQLite database outside replaceable source
and public/static directories. Default production path:

`/home/<pythonanywhere-username>/data/getbetter.sqlite3`

Allow `DATABASE_PATH` override and require the operator to create the
persistent directory before initial launch. Enable SQLite foreign-key
enforcement for every application connection. Use Flask-Migrate/Alembic for
schema setup and changes.

Do not require containers, background jobs, queues, Redis, external database
services, or paid APIs.

## 3. Deployment configuration

Document Python runtime, WSGI entry point, environment, `SECRET_KEY`,
`DATABASE_PATH`, migration command, and `create-user` command without
including secret values. Production startup fails clearly when required
configuration is absent. Keep source uploads/restarts independent of data
persistence.

Verify current host plan/runtime/storage/WSGI limits before launch; document
limits rather than silently degrading a required feature. Backups and restore
are explicitly outside MVP scope.

## 4. Verification and tasks

1. Exercise a clean host-compatible setup and production configuration.
2. Migrate a fresh database and provision two accounts.
3. Verify ownership and data persistence across application restart and code
   deployment.
4. Confirm the application uses the configured database and no database file
   is tracked or publicly served.
5. Document operator setup and limitations.
