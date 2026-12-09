# FR-01 — Account access and data isolation design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [FR-01](../specs/FR-01-account-access-and-data-isolation.md) |
| Requirement | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md) |
| Constraints | [NFR-02](../specs/NFR-02-responsive-and-accessible-use.md), [NFR-03](../specs/NFR-03-protect-personal-data.md), [NFR-05](../specs/NFR-05-modest-python-web-hosting.md) |
| Stack | [MVP technology stack](../specs/TECH-STACK.md) |

## 1. Design goal

Implement backend-only account provisioning, username/password sign-in,
sign-out, private-route protection, and per-account record authorization.
The design must keep credentials out of application logs and browser state,
and must make ownership checks a server-side invariant.

## 2. Proposed module structure

```text
src/hitchstep/
  __init__.py             # Application factory and extension setup
  config.py               # Environment-backed Flask configuration
  extensions.py           # db, migrate, login_manager, csrf
  models/
    user.py               # User SQLAlchemy model
  auth/
    __init__.py           # Auth blueprint registration
    cli.py                # create-user Flask CLI command
    forms.py              # LoginForm
    routes.py             # Sign-in and sign-out routes
  templates/
    auth/
      login.html
  static/
    css/
      base.css
```

Tests should mirror the implementation:

```text
tests/
  conftest.py
  test_auth.py
  test_authorization.py
  test_cli.py
```

The module structure is a starting point; task implementation may adjust
private module boundaries without changing public behavior.

## 3. Application configuration

Add environment-backed configuration for:

| Setting | Development/test default | Production behavior |
|---|---|---|
| `SECRET_KEY` | Test-only value | Required; application startup fails if absent |
| `DATABASE_PATH` | Isolated test or `instance/hitchstep.sqlite3` | Default is the PythonAnywhere persistent data path |
| `SESSION_COOKIE_HTTPONLY` | `True` | `True` |
| `SESSION_COOKIE_SAMESITE` | `Lax` | `Lax` |
| `SESSION_COOKIE_SECURE` | `False` only for local HTTP testing | `True` over production HTTPS |
| `PERMANENT_SESSION_LIFETIME` | No more than 7 days | No more than 7 days |

Initialize `SQLAlchemy`, `Migrate`, `LoginManager`, and `CSRFProtect` once
in the application factory. Enable SQLite foreign-key enforcement for every
application connection.

## 4. Data model

Create a `User` SQLAlchemy model and migration with:

- `id`: stable integer or UUID-style internal identifier
- `username`: display username
- `normalized_username`: Unicode case-folded username lookup key
- `password_hash`: Werkzeug password hash
- `created_at`: account creation timestamp

Rules:

- `normalized_username` is unique and non-null.
- `username` and `normalized_username` are non-null.
- `password_hash` is non-null and never contains plaintext.
- Add a non-null foreign key from future user-owned habits to `User.id`.
- Use SQLite-compatible uniqueness and foreign-key constraints.

Normalization is a shared function, not duplicated by provisioning and
login. Trim surrounding whitespace and apply Unicode case folding before
lookup or storage.

## 5. Flask-Login integration

The `User` model implements Flask-Login's required user methods and
properties.

The login manager:

- Loads the user from the stable identifier in the session.
- Redirects unauthenticated private requests to `/login`.
- Uses the application's standard not-found response for missing or
  unauthorized records where record-specific access is tested.

Session state contains only the Flask-Login user identifier and the
framework's required authentication marker. Mark the session permanent on
sign-in and enforce the configured lifetime.

## 6. Account provisioning task

Register a Flask CLI command named `create-user`.

### CLI flow

1. Read a username with a visible prompt.
2. Read the password using an input mechanism that disables terminal echo.
3. Prompt for password confirmation.
4. Trim and normalize the username.
5. Reject passwords shorter than 12 characters.
6. Reject duplicate normalized usernames.
7. Generate a hash using Werkzeug's maintained password-hashing API.
8. Insert the user in one SQLAlchemy transaction.
9. Commit before reporting success.
10. On duplicate, validation, or database failure, show an operator-readable
    error and do not print or log the password.

The password must never be accepted as a command-line argument. The command
must not expose the plaintext password in success output or application logs.
The database write must be rolled back if the commit fails.

## 7. Sign-in design

Serve a public sign-in page at `GET /login` and accept it at `POST /login`.

Use a Flask-WTF form containing:

- `username`
- `password`
- hidden CSRF token

### Sign-in sequence

```text
visitor
  -> GET /login
  -> Jinja login form
  -> POST /login with CSRF token
  -> normalize username
  -> query User by normalized_username
  -> check_password_hash submitted password
  -> login_user(user)
  -> redirect to protected tracker
```

Invalid credentials produce the same generic message for unknown usernames
and incorrect passwords. The response must not create an authenticated
session. A valid sign-in marks the session permanent and redirects to the
private tracker, using a safe `next` destination if implemented and
allowlisting local paths.

The login page uses a visible username label, password label, visible generic
error text, keyboard-visible controls, and associated field feedback. It must
remain usable at narrow widths and without JavaScript.

## 8. Sign-out design

Expose sign-out as `POST /logout` only.

The route:

1. Requires valid CSRF protection.
2. Calls Flask-Login's `logout_user`.
3. Clears authenticated session state.
4. Redirects to `/login`.

Logout is not exposed as a password, owner-id, or URL-triggered operation.

## 9. Private authorization boundary

Protect private views with `@login_required` or equivalent blueprint
authentication checks.

Every user-owned record read or mutation must use:

- `current_user.id` as the owner constraint
- the requested stable record identifier
- the SQLAlchemy owner relationship

Example authorization invariant:

```python
habit = db.session.scalar(
    select(Habit).where(
        Habit.id == habit_id,
        Habit.user_id == current_user.id,
    )
)
```

Do not accept a `user_id` or `owner_id` submitted by the browser as authority.
For a missing or unauthorized record, return the same not-found response used
for a nonexistent record. Check-in ownership is enforced through its
associated habit.

## 10. Security and failure behavior

- Store only password hashes.
- Do not log username/password form payloads.
- Protect login and logout POST submissions with CSRF.
- Use signed Flask sessions with the configured cookie attributes.
- Fail clearly at production startup when `SECRET_KEY` is absent.
- Never expose password hashes, SQL, stack traces, or private records in
  user-facing errors.
- Roll back failed provisioning and any later owned-record transaction.

## 11. User interface

The login page uses the shared semantic base layout and local CSS:

- one focused form in the main landmark
- page heading
- visible labels
- linked, field-specific error text
- full-width controls on narrow viewports
- touch-friendly control height and spacing
- visible keyboard focus
- no reliance on color alone

When a private request redirects to sign-in, preserve only a safe local
return path. Show the generic sign-in failure after validation or incorrect
credentials.

## 12. Verification plan

### Automated tests

1. Create an account through `create-user` and sign in successfully.
2. Provision a 12-character password and accept it.
3. Reject passwords shorter than 12 characters.
4. Verify that the database stores a password hash, not plaintext.
5. Verify the CLI does not echo or log a password.
6. Provision duplicate usernames with different casing and reject overwrite.
7. Resolve username case variants to the same account at sign-in.
8. Sign in with an unknown username and incorrect password; assert identical
   generic feedback and no session.
9. Sign out and verify private requests require a new sign-in.
10. Use two users and verify cross-account habit/check-in reads and mutations
    return not-found and make no change.
11. Submit missing or invalid CSRF tokens and verify no session or record
    mutation occurs.
12. Simulate provisioning database failure and verify rollback and no success
    message.
13. Start production configuration without `SECRET_KEY` and verify a clear
    startup failure.
14. Inspect production cookie attributes and verify permanent-session lifetime
    is no more than seven days.

### Manual checks

1. Use keyboard-only sign-in and sign-out.
2. Verify visible focus on username, password, submit, and logout controls.
3. Verify sign-in behavior at a narrow mobile viewport without horizontal
    overflow.
4. Verify generic credentials errors are announced in reading order.
5. Verify private-page redirects do not reveal personal data.

## 13. Task decomposition

Create implementation tasks in this order:

1. **App foundation:** application factory, environment configuration,
   extensions, SQLite foreign-key setup, and test database fixture.
2. **User schema:** `User` model and Flask-Migrate migration.
3. **Username utilities:** trim/case-fold normalization and uniqueness helper.
4. **Provisioning command:** interactive `create-user` flow and password-hash
   persistence.
5. **Login form and routes:** Flask-WTF form, authentication route, generic
   credential feedback, and safe redirect behavior.
6. **Session and logout:** Flask-Login setup, permanent-session limit,
   secure cookie settings, and CSRF-protected logout.
7. **Authorization helpers:** reusable owner-scoped query patterns and
   not-found behavior.
8. **Login template and CSS:** responsive, semantic, keyboard-accessible UI.
9. **Automated verification:** CLI, authentication, CSRF, session, and
   cross-account isolation tests.

## 14. Out of scope

Public registration, password reset, password changes, in-app account
administration, account deletion, MFA, social sign-in, email verification,
and account lockout administration.
