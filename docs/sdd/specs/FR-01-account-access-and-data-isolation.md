# FR-01 — Account access and data isolation

| Field | Value |
|---|---|
| Type | Functional specification |
| Status | Approved for implementation |
| Implements | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md) |
| Constraints | [NFR-03](../requirements/NFR-03-protect-personal-data.md), [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | MVP account provisioning, sign-in, sign-out, and ownership checks |

## 1. Purpose

Define how an operator provisions accounts, how users authenticate, and how
the application prevents one user from accessing another user's records.
Accounts are created through a backend operation; there is no public
registration page or endpoint.

This specification uses the approved Flask, Flask-Login, Flask-WTF,
Flask-SQLAlchemy, Werkzeug, and SQLite stack defined in
[TECH-STACK.md](./TECH-STACK.md).

## 2. Design decisions

1. **Provisioning interface:** provide a Flask CLI management command named
   `create-user`, run by an authorized operator from the host's shell or
   console. It is not an HTTP endpoint.
2. **Credentials:** identify accounts by username and authenticate with
   username and password. Do not require email addresses or an email service.
3. **Storage:** keep account records in the same persistent SQLite database
   used by the application, as specified by NFR-05 and TECH-STACK.md. Use one
   database for all users, not one database file per user.
4. **Ownership:** every user-owned record is associated with its owning user.
   The server enforces ownership on every read and write.
5. **No self-service administration:** public registration, password reset,
   and in-app account administration are not part of this MVP.

## 3. Account provisioning

### 3.1 Preconditions

- The application database schema has been initialized.
- The schema has been applied using Flask-Migrate/Alembic.
- The operator is authorized to access the host's application environment.
- The command uses the application's configured `DATABASE_PATH`, defaulting
  in production to
  `/home/<pythonanywhere-username>/data/getbetter.sqlite3`.

### 3.2 Flow

1. The operator runs `flask create-user` in the application's configured
   environment on the host.
2. The command prompts for a username and an initial password. Password input
   is read without echo and confirmed by re-entry; the password is not
   accepted as a command-line argument.
3. The command validates and normalizes the username, validates the password,
   and checks for an existing account.
4. If validation succeeds, the command hashes the password with Werkzeug's
   password-hashing utility and inserts the account through
   Flask-SQLAlchemy in a database transaction.
5. The operator securely communicates the username and initial password to
   the intended user outside the application.
6. The command reports success without printing or logging the password.

### 3.3 Provisioning rules

- The password must not be accepted as a command-line argument, written to
  application logs, or stored in plaintext.
- Use Werkzeug's `generate_password_hash` and `check_password_hash` APIs
  with their maintained password-storage defaults. Do not implement a custom
  hash or store plaintext or reversible passwords.
- Passwords must contain at least 12 characters. The implementation must not
  impose composition rules such as mandatory uppercase, digit, or symbol
  combinations.
- Usernames are trimmed before storage. Derive the normalized username key
  using Unicode case folding and enforce uniqueness on that key in SQLite.
  Login lookup uses the same normalization.
- Provisioning a username that already exists fails without changing the
  existing account or password.
- Invalid input or database errors produce a clear failure result. The
  command must not report success unless the transaction commits.
- Only an operator with host-level access can invoke the command. No
  unauthenticated or user-facing route may perform provisioning.

## 4. Sign-in

### 4.1 Flow

1. A signed-out user submits username and password through a CSRF-protected
   Flask-WTF login form over HTTPS.
2. The server applies the same username normalization as provisioning and
   looks up the account using Flask-SQLAlchemy.
3. Werkzeug verifies the submitted password against the stored password
   hash.
4. If valid, Flask-Login establishes the authenticated session and redirects
   the user to the private tracker.
5. If invalid, the server does not authenticate the user and shows a generic
   error that does not distinguish an unknown username from a wrong password.

### 4.2 Session rules

- Flask's signed session cookie carries Flask-Login state; it contains no
  password, password hash, or habit data. A signed cookie is not encrypted,
  so only the minimum session data is stored in it.
- Configure Flask cookies as `SESSION_COOKIE_HTTPONLY=True` and
  `SESSION_COOKIE_SAMESITE="Lax"`. Set `SESSION_COOKIE_SECURE=True` in
  production, where the application is served over HTTPS.
- Set Flask's permanent-session lifetime to no more than 7 days and mark the
  authenticated session permanent at sign-in. A shorter lifetime is allowed.
- Load Flask's `SECRET_KEY` from deployment configuration, never commit it,
  and fail clearly in production if it is missing; do not silently use a
  known default.
- Protect login and logout POST forms, and other state-changing forms, with
  Flask-WTF CSRF protection.

## 5. Private-page and record authorization

- Protect private Flask views with Flask-Login authentication.
- A request without a valid session is redirected to the sign-in page and
  must not reveal private data.
- For each record read or mutation, obtain the authenticated user's ID from
  Flask-Login and constrain the SQLAlchemy query by both the requested record
  and that owner ID. For check-ins, enforce ownership through the associated
  habit.
- Client-provided user IDs are never trusted to select or authorize records.
- A request for another user's record is denied without returning or
  changing that record. For record-specific pages, the application should
  return the same not-found response it uses for a nonexistent record, so
  ownership is not disclosed.
- User-owned database records must carry an ownership relationship to the
  account. The implementation should enforce referential integrity in SQLite
  where supported by the selected schema.

## 6. Sign-out

1. The signed-in user submits the CSRF-protected logout form using POST.
2. Flask-Login logs the user out; the application clears authenticated
   session state and expires the session cookie.
3. The user is redirected to the sign-in page or another public page.
4. Subsequent requests to private pages require a new valid sign-in.

## 7. Data model boundary

The `User` SQLAlchemy model and its SQLite table store, at minimum:

- Stable internal account identifier.
- Display username and normalized username key with a uniqueness constraint
  on the normalized key.
- Password hash.
- Account creation timestamp.

Habits and check-ins remain in the shared SQLite database and reference the
owning account directly or through their parent habit. SQLAlchemy models and
Flask-Migrate/Alembic migrations manage schema changes. The database path
comes from `DATABASE_PATH`, using the production default defined in
TECH-STACK.md. Account data and habit/check-in data must not be duplicated
into the browser as a source of truth.

## 8. Failure and feedback behavior

- Invalid credentials produce a generic sign-in error.
- Invalid provisioning input, duplicate usernames, and database failures
  produce an operator-readable error without revealing secrets.
- A failed database write leaves no partially provisioned account.
- Unexpected errors do not render stack traces, password values, or private
  records to the user.

## 9. Verification cases

1. Run `flask create-user`, provision an account, and verify that it can sign
   in through the Flask login form.
2. Inspect the SQLite database and verify that it contains a password hash,
   not the submitted password.
3. Verify that password entry is not echoed and that command output and
   application logs do not contain the password.
4. Verify that a password shorter than 12 characters is rejected and an
   otherwise-valid password of at least 12 characters can be provisioned.
5. Attempt to provision the same username with different letter casing and
   verify that the existing account is not overwritten.
6. Attempt sign-in with an unknown username and with an incorrect password;
   verify that the user-facing errors are indistinguishable and neither
   creates a session.
7. Verify that a username with different letter casing resolves to the same
   account at sign-in.
8. Verify that signed-out requests cannot access private pages or perform
   private actions.
9. With two accounts, attempt to read and modify each other's records by
   changing record identifiers or submitted fields; verify denial and no
   data change.
10. Sign out and verify that the previous session cannot access private
    pages.
11. Verify that the application's production startup validation fails clearly
    when `SECRET_KEY` is absent.
12. Verify the production session cookie has `HttpOnly`, `SameSite=Lax`, and
    `Secure` attributes, and that the configured session lifetime is no more
    than 7 days.

## 10. Out of scope

Public registration, in-app account administration, password changes,
password recovery, email verification, social sign-in, multi-factor
authentication, account deletion, and account lockout administration.

## 11. Implementation notes

- Username character rules and exact database column names remain
  implementation details.
