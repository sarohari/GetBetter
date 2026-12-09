# NFR-03 - Protect personal data

| Field | Value |
|---|---|
| Type | Non-functional specification |
| Status | Approved for implementation |
| Implements | [NFR-03](../requirements/NFR-03-protect-personal-data.md) |
| Related requirements | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md), [FR-03](../requirements/FR-03-manage-a-habit-lifecycle.md), [FR-05](../requirements/FR-05-record-and-correct-check-ins.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | Credentials, private data authorization, transport, and secret handling |

## 1. Purpose

Define the privacy and secret-handling implementation that protects account
credentials and personal habit/check-in data.

## 2. Credentials

- Store password hashes using Werkzeug's maintained password hashing utilities.
- Never store plaintext or reversible passwords.
- Never log passwords, password hashes, or password-form submissions.
- Use HTTPS in production where the hosting platform supports it.
- Provision passwords without command-line arguments and communicate initial
  credentials outside the application.

## 3. Authorization

- Every private page and state-changing request requires a valid authenticated
  session.
- Scope habit and check-in queries by `current_user.id` and ownership.
- Never trust submitted owner or user identifiers for authorization.
- For record-specific requests, deny missing and unauthorized records in the
  same privacy-preserving way.
- Enable SQLite foreign-key enforcement and preserve ownership relationships
  for Habit and CheckIn records.

## 4. Session and request protection

- Store only the signed-in stable account identifier in the Flask-Login session.
- Configure signed-session cookies as HttpOnly and SameSite=Lax.
- Use Secure cookies in production HTTPS deployments.
- Limit permanent session lifetime to no more than seven days.
- Protect login, logout, lifecycle, edit, delete, and check-in POST forms with
  Flask-WTF CSRF validation.

## 5. Secrets and configuration

- Load `SECRET_KEY`, `DATABASE_PATH`, and environment settings outside source
  control.
- Production startup fails clearly when required secrets are missing.
- Never commit credentials, secret values, or local database files.
- Keep the SQLite database outside public/static paths and source storage.

## 6. Error handling

- Do not render stack traces, SQL, credentials, password hashes, or private
  records in user-facing errors.
- Server logs must not contain submitted passwords or secret values.
- Database and ownership failures return clear, privacy-preserving feedback.

## 7. Verification

1. Inspect stored account data and verify only a password hash is retained.
2. Attempt another user's record URL or form value and verify denial and no
   change.
3. Attempt private actions with no session or an expired session and verify no
   data read or mutation.
4. Inspect production cookie attributes and secret startup behavior.
5. Verify failed requests do not expose SQL, private records, or secret values.

## 8. Out of scope

Security certification, regulatory compliance claims, MFA, and advanced
threat monitoring.
