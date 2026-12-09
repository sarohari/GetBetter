# Task — Implement account access and data isolation

| Field | Value |
|---|---|
| Type | Functional implementation task |
| Status | Ready |
| Design | [FR-01 design](../design/FR-01-account-access-and-data-isolation.md) |
| Specification | [FR-01](../specs/FR-01-account-access-and-data-isolation.md) |
| Requirement | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md) |

## Objective

Implement operator-only account provisioning, username/password sign-in,
sign-out, secure sessions, and reusable owner-scoped authorization patterns.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)

## Work items

- [ ] Add the User model and migration with display and normalized username,
  unique normalized username, password hash, and creation timestamp.
- [ ] Add one shared username trim/Unicode-casefold helper.
- [ ] Implement interactive `flask create-user`; read password without echo,
  confirm it, reject fewer than 12 characters and duplicates, hash with
  Werkzeug, and commit atomically.
- [ ] Implement Flask-Login user loading and CSRF-protected `GET/POST /login`
  and `POST /logout`.
- [ ] Return generic invalid-credential feedback; set permanent sessions to
  no more than seven days and configure cookie attributes per design.
- [ ] Require production `SECRET_KEY`; add responsive accessible login UI.
- [ ] Establish owner-scoped query and privacy-preserving not-found patterns
  for feature routes.
- [ ] Ensure passwords, hashes, secrets, and private records do not appear in
  user-facing errors or logs.

## Acceptance criteria

1. Operator-provisioned accounts can sign in; public registration is absent.
2. Passwords are never stored or logged in plaintext; the CLI does not echo
   them or accept them as command-line arguments.
3. Username case variants resolve to one unique account.
4. Unknown username and wrong password produce indistinguishable feedback
   and neither creates a login session.
5. Sign-out invalidates authenticated access and requires POST plus CSRF.
6. Private views require authentication; user-owned reads/writes are scoped
   to `current_user.id`.
7. Missing and foreign record requests do not disclose ownership.
8. Production startup fails clearly without `SECRET_KEY`; session cookie
   settings and lifetime match the design.

## Verification

Add Flask client and CLI tests for valid/invalid provisioning, hash-only
storage, duplicate normalization, login/logout, CSRF, session settings,
production secret validation, and two-account isolation. Simulate a failed
provisioning commit and verify rollback/no success. Check keyboard access
and narrow sign-in rendering.

## Out of scope

Self-registration, account administration, password change/recovery, email
verification, MFA, social sign-in, and account deletion.
