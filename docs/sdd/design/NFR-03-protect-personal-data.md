# NFR-03 — Protect personal data design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [NFR-03](../specs/NFR-03-protect-personal-data.md) |
| Requirement | [NFR-03](../requirements/NFR-03-protect-personal-data.md) |
| Related designs | [FR-01](./FR-01-account-access-and-data-isolation.md), [FR-03](./FR-03-manage-a-habit-lifecycle.md), [FR-05](./FR-05-record-and-correct-check-ins.md), [TECH-STACK](./TECH-STACK.md) |

## 1. Design goal

Establish privacy/security invariants that feature implementations must
preserve for credentials, sessions, record authorization, and error handling.

## 2. Credentials and configuration

Use Werkzeug maintained password hashing and verification. Store only hashes;
never log submitted passwords or hashes. Provision credentials via the
interactive backend CLI, not an HTTP endpoint or command-line password
argument.

Read `SECRET_KEY`, database path, and environment settings from deployment
configuration. Production startup fails clearly if required secrets are
missing. Keep database and secrets out of source control and public/static
paths. Use HTTPS in production where the host supports it.

## 3. Sessions and request integrity

Use Flask-Login with only the stable user identifier in signed session state.
Set cookies `HttpOnly`, `SameSite=Lax`, and `Secure` under production HTTPS.
Limit permanent lifetime to seven days maximum. Protect all state-changing
forms, including login/logout, with Flask-WTF CSRF.

## 4. Authorization invariant

Every private view requires authentication. Every record query and mutation
must constrain the requested record through `current_user.id`; check-ins
derive ownership through their parent habit. Never authorize from submitted
owner identifiers. Return the same not-found result for missing and
unauthorized record-specific requests.

Enable SQLite foreign keys and preserve ownership relationships through
non-null database constraints where appropriate.

## 5. Error and logging boundary

Users receive clear but privacy-preserving errors. Never expose stack traces,
SQL, credentials, hashes, or another user's data. Server logs must exclude
password input and secret values. Roll back failed writes and do not produce
success-shaped responses.

## 6. Verification

Test hash-only storage, cross-account read/write denial, unauthenticated and
expired sessions, CSRF, production secret validation, cookie attributes, and
error/log redaction. Include adversarial owner-ID submissions in feature
tests.

## 7. Implementation tasks

1. Enforce secure configuration/session defaults in the app factory.
2. Establish owner-scoped query patterns and SQLite foreign keys.
3. Audit logging and user-facing exception paths.
4. Add focused isolation, session, CSRF, configuration, and redaction tests.

Security certification, regulatory claims, MFA, and threat monitoring remain
out of scope.
