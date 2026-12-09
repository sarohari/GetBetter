# NFR-05 - Support modest Python web hosting

| Field | Value |
|---|---|
| Type | Non-functional specification |
| Status | Approved for implementation |
| Implements | [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md) |
| Related requirements | [NFR-01](../requirements/NFR-01-lightweight-application.md), [NFR-03](../requirements/NFR-03-protect-personal-data.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | Conventional Python hosting and persistent SQLite deployment |

## 1. Purpose

Define deployment and persistence behavior for the initial PythonAnywhere
target and compatible modest Python hosting accounts.

## 2. Runtime and infrastructure

- Deploy as a conventional WSGI Flask application.
- Do not require containers, background workers, task queues, or multiple
  application servers.
- Do not require Redis, caches, external databases, or paid third-party APIs.
- Use Flask-SQLAlchemy/SQLite for all core account, habit, and check-in data.
- Use persistent storage outside replaceable application source and public
  static directories.

## 3. SQLite configuration

- Use one SQLite database file on the hosting account.
- Default production to
  `/home/<pythonanywhere-username>/data/getbetter.sqlite3`.
- Permit `DATABASE_PATH` deployment configuration to override the default.
- Create the persistent data directory before first launch.
- Enable SQLite foreign-key enforcement for application connections.
- Use Flask-Migrate/Alembic migrations for schema initialization and changes.

## 4. Deployment configuration

Document without secrets:

- Python runtime.
- WSGI entry point.
- `SECRET_KEY` configuration.
- `DATABASE_PATH` configuration.
- Environment setting.
- Migration command.
- Account-provisioning command.

Production startup must fail clearly if required configuration is absent.
Application source must not contain secret values or user database files.

## 5. Persistence across deployments

- Keep the database outside the source checkout and outside static/public paths.
- Routine code deployment or process restart must not replace or delete it.
- A single account database stores multiple users and enforces ownership
  through account, habit, and check-in relationships.
- Database backup and restore are out of scope for the MVP.

## 6. Deployment limitations

- Document PythonAnywhere-compatible Python, storage, WSGI, and database
  constraints before launch.
- Document that hosting free-plan availability and limits are subject to
  provider terms.
- If a plan limitation blocks a required capability, surface it before launch
  rather than silently degrading the feature.

## 7. Verification

1. Configure a clean PythonAnywhere-compatible environment and launch with
   SQLite outside source/static storage.
2. Provision two accounts and verify account, habit, and check-in ownership.
3. Restart the application and verify saved records remain.
4. Deploy a code change and verify the database is unchanged and readable.
5. Verify core operations use only the configured SQLite database file.
6. Review deployment instructions and verify no secrets or private database
   files are committed.

## 8. Out of scope

High availability, horizontal scaling, automated infrastructure, guaranteed
free-tier availability, and database backup/restore.
