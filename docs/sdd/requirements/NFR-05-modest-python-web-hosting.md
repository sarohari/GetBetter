# NFR-05 — Support modest Python web hosting

| Field | Value |
|---|---|
| Type | Non-functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | NFR-01, NFR-03 |

## Requirement

The MVP shall be deployable as a small Python web application on a modest
hosting service, with PythonAnywhere as the initial hosting target. User and
habit data shall be stored in a SQLite database file on the same hosting
account as the application.

## Rationale

The product should be affordable to operate during early development and
testing without requiring complex infrastructure.

## Scope and constraints

- Core operation must not require background workers, containers, or
  multiple application servers.
- The application should be compatible with a conventional Python web
  application deployment model.
- A single SQLite database file shall store provisioned user accounts,
  habits, and check-ins. Each user's habits and check-ins must be associated
  with that user's account and isolated as required by
  [FR-01](./FR-01-account-access-and-data-isolation.md).
- The SQLite database file shall reside on persistent, non-public storage on
  the same hosting account as the application. It must not be placed in a
  public/static directory, committed to version control, or stored in
  temporary storage.
- The database file must be kept separate from replaceable application source
  files so routine application restarts or code deployments do not erase
  user data.
- Core operation must not require an external database service.
- Deployment instructions must identify required configuration and
  environment variables without including secrets.
- Free-plan availability and limits are subject to the hosting provider's
  current terms; the product must not assume a particular quota or feature is
  permanent.

## Acceptance criteria

1. Given the documented deployment steps and a compatible Python hosting
   account, an operator can configure and launch the application without a
   paid external service being required for core workflows.
2. Given two provisioned users, when their accounts, habits, and check-ins are
   stored, then the SQLite database associates each user's records with the
   correct account and application access remains isolated.
3. Given an application restart or code deployment under the selected hosting
   setup, saved accounts, habits, and check-ins remain available.
4. Given the deployed application, when it reads or writes core user data,
   then it uses the hosted SQLite database file and does not require an
   external database service.
5. Given a hosting-plan limitation that affects a required capability, that
   limitation is documented before launch rather than silently degrading the
   feature.

## Out of scope

High availability, horizontal scaling, automated cloud infrastructure, and
guaranteed permanent hosting on any provider's free tier. Database backup
and restore are also out of scope for the MVP; data loss may occur if the
database file or hosting account is lost.
