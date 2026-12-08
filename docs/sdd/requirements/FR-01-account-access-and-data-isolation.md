# FR-01 — Account access and data isolation

| Field | Value |
|---|---|
| Type | Functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | NFR-03 |

## Requirement

The application shall allow a user to sign in to a private account and shall
limit that user to their own habits and check-ins.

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
- Account registration, sign-in, and sign-out are in scope for the initial
  hosted MVP.
- Requests for records must be scoped to the signed-in user, not merely to a
  record identifier supplied by the browser.
- Password recovery, social sign-in, and multi-factor authentication are not
  required for the initial MVP.

## Acceptance criteria

1. Given a valid account, when its owner signs in, then the owner can access
   their tracker.
2. Given a signed-out visitor, when they request a private tracker page, then
   the application does not reveal personal records and directs them to sign
   in.
3. Given two accounts with separate data, when either account views, changes,
   or deletes a record, then the other account's records remain inaccessible
   and unchanged.
4. Given a signed-in user, when they sign out, then subsequent private-page
   requests require authentication.

## Out of scope

Public profiles, sharing, messaging, household accounts, and social login.

## Open questions for review

- Is open self-registration desired for the first hosted deployment, or should
  account creation be restricted to the owner during early testing?
