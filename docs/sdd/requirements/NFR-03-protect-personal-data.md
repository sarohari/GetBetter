# NFR-03 — Protect personal data

| Field | Value |
|---|---|
| Type | Non-functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | FR-01, FR-03, FR-05 |

## Requirement

The application shall protect account credentials and personal habit data
against unauthorized access and accidental exposure.

## Rationale

Habits can reveal sensitive details about a person's health, routines, and
relationships. Privacy and safe account handling are required even for an
early MVP.

## Scope and constraints

- Passwords must be stored using a standard, purpose-built password-hashing
  mechanism; plaintext and reversible password storage are prohibited.
- Private data access must be authorized on the server for every relevant
  request and scoped to the authenticated owner.
- State-changing requests must use a protection appropriate to the chosen
  web framework and authentication approach.
- Secrets and production credentials must not be committed to source control.
- Production deployment must use encrypted transport where the hosting
  platform supports it.
- The application must avoid exposing personal records in error pages or
  diagnostic output visible to users.

## Acceptance criteria

1. Given the stored account data, when inspected through the supported
   application interfaces, then the original password is not recoverable.
2. Given a user requesting another user's record by changing a URL or form
   value, when the request is processed, then access is denied and no
   unauthorized change occurs.
3. Given an invalid or expired authentication session, when a private action
   is attempted, then the action is not performed.
4. Given a production configuration, when secrets are required, then they are
   supplied outside committed application source.

## Out of scope

Security certification, regulatory compliance claims, and advanced
authentication options such as multi-factor authentication.

## Open questions for review

- Before public launch, decide whether self-registration is acceptable or
  whether accounts should be invitation-only.
