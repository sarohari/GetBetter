# Task — Enforce personal-data protection invariants

| Field | Value |
|---|---|
| Type | Cross-cutting security task |
| Status | Ready |
| Design | [NFR-03 design](../design/NFR-03-protect-personal-data.md) |
| Specification | [NFR-03](../specs/NFR-03-protect-personal-data.md) |
| Requirement | [NFR-03](../requirements/NFR-03-protect-personal-data.md) |

## Objective

Apply consistent credential, authorization, request-integrity, secret, and
error-handling protections throughout the application.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- [FR-01 account access](./FR-01-account-access-and-data-isolation.md)
- Execute alongside feature work that reads/writes personal records.

## Work items

- [ ] Verify all private endpoints require authentication.
- [ ] Verify every owned record query and mutation enforces the authenticated
  owner on the server; do not trust submitted owner identifiers.
- [ ] Use Werkzeug password hashing and ensure no plaintext/hash is logged.
- [ ] Configure session cookie flags and lifetime; require production secret.
- [ ] Protect state-changing forms with CSRF.
- [ ] Enable SQLite foreign keys and preserve ownership references.
- [ ] Redact secrets and personal data from logs/errors; avoid SQL and
  traceback disclosure.
- [ ] Use HTTPS in production where host support exists.

## Acceptance criteria

1. Cross-account reads and writes are denied without changing data.
2. Signed-out/expired-session private requests do not perform actions.
3. Password storage is hash-only; submitted passwords are absent from logs.
4. CSRF failures cause no mutation.
5. Production secrets are external and required configuration fails clearly.
6. User-facing errors do not expose SQL, stack traces, credentials, or
   another user's records.

## Verification

Run two-account authorization tests, unauthenticated/expired session tests,
CSRF tests, hash and log-redaction checks, production configuration tests,
cookie inspection, and failure-path checks.

## Out of scope

Security certification, regulatory compliance, MFA, and advanced threat
monitoring.
