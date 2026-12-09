# Task — Prepare modest-host deployment and persistence

| Field | Value |
|---|---|
| Type | Deployment implementation task |
| Status | Ready |
| Design | [NFR-05 design](../design/NFR-05-modest-python-web-hosting.md) |
| Specification | [NFR-05](../specs/NFR-05-modest-python-web-hosting.md) |
| Requirement | [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md) |

## Objective

Make the application deployable via conventional WSGI hosting with persistent
SQLite storage and documented operator configuration.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- [FR-01 account provisioning](./FR-01-account-access-and-data-isolation.md)
- Database migrations for account, habit, and check-in models.

## Work items

- [ ] Configure production SQLite path default and `DATABASE_PATH` override.
- [ ] Keep data outside source, replaceable deployment files, and public
  static paths.
- [ ] Document host-supported Python runtime, WSGI entry point, required
  configuration, migrations, and provisioning command.
- [ ] Ensure production uses WSGI, not Flask's development server.
- [ ] Document host-plan/runtime/storage constraints and verify them before
  launch; do not promise unsupported capabilities.
- [ ] Verify restart and code upload do not replace the database file.
- [ ] State explicitly that backup/restore is outside MVP scope.

## Acceptance criteria

1. A clean host-compatible environment can launch through WSGI.
2. The database is on persistent non-public storage at the configured path.
3. Migrations initialize schema; two accounts can be provisioned and isolated.
4. Restart and code deployment preserve existing data.
5. Missing required production configuration fails clearly.
6. No database or secret value is committed or publicly served.

## Verification

Run a clean deployment/configuration check, migrate a fresh database,
provision two test accounts, verify persistence across restart/deploy, and
inspect tracked files and static routes for private artifacts.

## Out of scope

High availability, horizontal scaling, automated infrastructure, guaranteed
free-tier availability, and database backup/restore.
