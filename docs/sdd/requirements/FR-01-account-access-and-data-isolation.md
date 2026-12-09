# FR-01 — Account access and data isolation

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P0 — MVP |
| Status | Approved for implementation |
| Related requirements | NFR-03, NFR-05 |

## Requirement

The application shall allow users with provisioned accounts to sign in to
private accounts, and shall limit each user to their own habits and
check-ins. An authorized operator shall be able to add an account through a
backend-only provisioning step.

## Rationale

The app is intended to hold personal routine and social-activity information.
If deployed on a publicly reachable host, one user's records must not be
visible or editable by another user.

## User outcome

As a user, I can return to my private tracker and continue using my own data
without seeing another account's records.

## Scope and rules

- A user must be authenticated before accessing personal habit or check-in
  pages.
- Public self-registration is not part of the initial MVP.
- An authorized operator provisions each account through a backend-only
  operation that accepts a username and password. The operation must not be
  available as a public sign-up page or unauthenticated web endpoint.
- Account passwords must contain at least 12 characters.
- The backend stores a password hash, never the plaintext password. The
  provisioning operation must not log or display the plaintext password.
- The operator communicates the account credentials securely to the user
  outside the application.
- Sign-in and sign-out are available to provisioned users.
- Requests for records must be scoped to the signed-in user, not merely to a
  record identifier supplied by the browser.
- Password recovery, social sign-in, and multi-factor authentication are not
  required for the initial MVP.

## Acceptance criteria

1. Given a valid account, when its owner signs in, then the owner can access
   their tracker.
2. Given an authorized operator, when they provision an account with a
   username and password, then that account can sign in.
3. Given a provisioning operation, when the password is stored, then only a
   secure password hash is persisted and the plaintext password is not logged
   or displayed by the application.
4. Given a password shorter than 12 characters, when the operator attempts to
   provision the account, then provisioning is rejected with a clear error.
5. Given a password of at least 12 characters, when the operator provisions an
   otherwise-valid account, then the account can be created.
6. Given a signed-out visitor, when they request a private tracker page, then
   the application does not reveal personal records and directs them to sign
   in.
7. Given two accounts with separate data, when either account views, changes,
   or deletes a record, then the other account's records remain inaccessible
   and unchanged.
8. Given a signed-in user, when they sign out, then subsequent private-page
   requests require authentication.

## Out of scope

Public self-registration, in-app account administration, password recovery,
user-managed password changes, public profiles, sharing, messaging, household
accounts, and social login for the initial MVP.
