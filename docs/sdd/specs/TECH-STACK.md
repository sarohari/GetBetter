# MVP technology stack

| Field | Value |
|---|---|
| Type | Architecture decision |
| Status | Approved for MVP |
| Scope | MVP web application and initial deployment |
| Primary constraints | Lightweight app, PythonAnywhere target, hosted SQLite, private user data |

## 1. Decision summary

Build the MVP as a server-rendered Python web application:

- **Runtime:** Python 3.12.x, using the latest patch version supported by the
  selected host.
- **Web framework:** Flask 3.x.
- **Database:** SQLite, accessed through Flask-SQLAlchemy and SQLAlchemy 2.x.
- **Schema migrations:** Flask-Migrate, backed by Alembic.
- **Authentication:** Flask-Login with Flask's signed session cookie.
- **Password hashing:** Werkzeug's password-hashing utilities.
- **Form handling and CSRF:** Flask-WTF.
- **UI:** Jinja templates, semantic HTML, locally served custom CSS, and
  minimal vanilla JavaScript.
- **Hosting:** PythonAnywhere WSGI deployment, with the SQLite file stored in
  persistent, non-public storage on the same hosting account.
- **Tests and code quality:** pytest and Ruff.

Use the latest compatible maintained patch releases when implementation
begins, then pin the resolved dependencies in the project's dependency files.
Before deployment, verify the host's currently supported Python versions,
storage behavior, and plan limits.

## 2. Component choices

| Concern | Choice | Purpose |
|---|---|---|
| Request handling | Flask | Small Python web framework suitable for server-rendered pages and WSGI hosting. |
| Templates | Jinja, included with Flask | Render pages on the server; core flows do not depend on a JavaScript application shell. |
| Database access | Flask-SQLAlchemy / SQLAlchemy 2.x | Define and query account, habit, and check-in records in the shared SQLite database. |
| Schema changes | Flask-Migrate / Alembic | Track and apply database schema migrations as the app evolves. |
| Login state | Flask-Login and Flask session | Load the signed-in user and protect private pages. |
| Password storage | Werkzeug password hashing | Hash and verify passwords with a standard library implementation; never store plaintext passwords. |
| Forms and CSRF | Flask-WTF | Validate server-submitted forms and provide CSRF protection for state-changing requests. |
| Frontend styling | Custom CSS, served by the app | Create a responsive, modern visual design without a large UI framework or external CDN dependency. |
| Browser scripting | Vanilla JavaScript, optional | Small progressive enhancements only; core create, check-in, and navigation flows work without it. |
| Tests | pytest and Flask test client | Exercise request flows, authorization, validation, and persistence. |
| Lint and formatting | Ruff | Provide one lightweight tool for Python linting and formatting. |
| Deployment interface | WSGI | Run the Flask application using the host's supported Python web-app interface. |

No separate frontend build system, Node.js runtime, paid database service,
cache, queue, analytics platform, or external API is required for the MVP.

## 3. Application structure

Keep application code under `src/`, requirements and design documentation
under `docs/sdd/`, and tests under `tests/`.

Proposed source layout:

```text
src/
  hitchstep/
    __init__.py       # Application factory and extension initialization
    config.py         # Environment-backed configuration
    extensions.py     # Shared Flask extensions
    models/           # SQLAlchemy models
    auth/             # Login, logout, and account-provisioning command
    habits/           # Habit and check-in routes and domain logic
    templates/        # Jinja templates
    static/
      css/            # Locally served styles
      js/             # Optional progressive enhancements
tests/
  conftest.py
  ...
```

Keep the account-provisioning command in the application's backend command
interface. Do not expose it as a public route. The precise module boundaries
may change during implementation while preserving the responsibilities above.

## 4. Data and persistence

- Use one SQLite database file for all users, habits, and check-ins.
- On PythonAnywhere, use
  `/home/<pythonanywhere-username>/data/hitchstep.sqlite3` as the default
  database file location. Create the `data` directory under the hosting
  account before first launch.
- Keep the database in persistent, non-public storage, outside the source
  checkout and public/static paths. Restrict access to the hosting account.
- Allow the default path to be overridden using the `DATABASE_PATH`
  deployment setting.
- Use SQLAlchemy models and migrations to evolve the schema; do not rely on
  ad hoc table creation during application startup.
- Associate each habit with its owner account. Check-ins are associated with
  their habit and are authorized through that ownership relationship.
- Enable SQLite foreign-key enforcement for application connections.
- Never treat browser storage as the source of truth for account, habit, or
  check-in data.
- Database backup and restore are out of scope for the MVP. The operator and
  users accept the risk of losing data if the database file or hosting
  account is lost.

SQLite is appropriate for the initial small, single-host MVP. If future
traffic or concurrent writes exceed the host/database's practical limits,
revisit the database choice as a separately reviewed architecture change.

## 5. Authentication and security configuration

- Use Flask-Login for authenticated-user loading and route protection.
- Use Werkzeug's password hashing and verification functions; do not write a
  custom password-hashing algorithm.
- Use a Flask CLI management command for operator-run account provisioning.
  Prompt for passwords without echo and do not accept passwords as command
  line arguments.
- Store only the signed-in user's stable identifier in the session; do not
  store passwords, password hashes, or habit data in the session cookie.
- Set the session signing secret from an environment variable or host
  configuration. Production startup must fail clearly if it is missing.
- Configure cookies as `HttpOnly`, `SameSite=Lax`, and `Secure` under HTTPS.
  Enforce the session lifetime specified in the reviewed FR-01 specification.
- Use Flask-WTF CSRF protection for state-changing form submissions.
- Scope every record read and write to the authenticated user on the server;
  never authorize access using a client-submitted owner identifier.
- Use encrypted HTTPS transport in production when supported by the host.
- Keep secrets and the SQLite database out of version control and public
  static files.

## 6. User interface

- Render pages using Jinja templates and ordinary HTML forms.
- Use a small, mobile-first custom CSS system with reusable color, spacing,
  typography, and focus styles.
- Use system fonts initially to avoid external font requests.
- Use semantic page structure, visible keyboard focus, accessible labels, and
  validation messages that are not color-only, in line with NFR-02.
- Do not require JavaScript for sign-in, habit creation, check-ins, or
  progress review.
- Serve styles and scripts from the application rather than a third-party
  CDN so core rendering has no external runtime dependency.

## 7. Configuration and environments

Keep configuration outside committed source. At minimum, production
configuration supplies:

- A strong, unique session signing secret.
- `DATABASE_PATH`, defaulting in production to
  `/home/<pythonanywhere-username>/data/hitchstep.sqlite3`.
- An application environment setting distinguishing development, test, and
  production behavior.

Development may use `instance/hitchstep.sqlite3`; tests must use an isolated
temporary database. Neither may connect to or alter the production database.

## 8. Hosting and operations

- Deploy the Flask application through the host's supported WSGI setup.
- Do not use Flask's development server in production.
- The MVP does not require containers, background workers, a task queue, or a
  separate database server.
- Keep the SQLite database outside replaceable application files so code
  uploads and application restarts do not erase it.
- Document initial database migration, account provisioning, and deployment
  configuration.
- No backup or restore process is provided for the MVP.
- Verify PythonAnywhere's current plan support and storage limits before
  deployment; do not assume any free-plan feature or quota is permanent.

## 9. Dependency management

- Maintain a production dependency file suitable for host installation and a
  separate development dependency set for tests and linting.
- Pin the exact versions used for a deployment after confirming compatibility
  with the selected PythonAnywhere Python runtime.
- Add a dependency only when it has a documented purpose in this file or an
  approved feature specification.
- Review dependency updates for compatibility before applying them to the
  production environment.

## 10. Traceability

This stack is intended to support:

- NFR-01 — lightweight application.
- NFR-02 — responsive and accessible use.
- NFR-03 — personal-data protection.
- NFR-04 — maintainable and extensible design.
- NFR-05 — modest Python web hosting and SQLite persistence.
- FR-01 — backend account provisioning, authentication, and ownership checks.
- FR-02 and later habit/check-in requirements — server-rendered user flows and
  per-user persistence.

## 11. Accepted decisions and operational notes

- Flask, SQLite, and server-rendered pages are approved for the MVP.
- Python 3.12.x is the target runtime; verify that it is available on the
  selected PythonAnywhere plan when deploying.
- The proposed source layout and dependency-management approach are approved.
- The production database path is
  `/home/<pythonanywhere-username>/data/hitchstep.sqlite3`, with
  `DATABASE_PATH` available to override it.
- Backups and restore procedures are intentionally excluded from the MVP.
