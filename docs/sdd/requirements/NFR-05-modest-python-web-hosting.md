# NFR-05 — Support modest Python web hosting

| Field | Value |
|---|---|
| Type | Non-functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | NFR-01, NFR-03 |

## Requirement

The MVP shall be deployable as a small Python web application on a modest
hosting service, with PythonAnywhere as the initial hosting target.

## Rationale

The product should be affordable to operate during early development and
testing without requiring complex infrastructure.

## Scope and constraints

- Core operation must not require background workers, containers, or
  multiple application servers.
- The application should be compatible with a conventional Python web
  application deployment model.
- Persistent data must use a storage option available to the selected host
  and deployment plan.
- Deployment instructions must identify required configuration and
  environment variables without including secrets.
- Free-plan availability and limits are subject to the hosting provider's
  current terms; the product must not assume a particular quota or feature is
  permanent.

## Acceptance criteria

1. Given the documented deployment steps and a compatible Python hosting
   account, an operator can configure and launch the application without a
   paid external service being required for core workflows.
2. Given an application restart under the selected hosting setup, saved
   habits and check-ins remain available.
3. Given a hosting-plan limitation that affects a required capability, that
   limitation is documented before launch rather than silently degrading the
   feature.

## Out of scope

High availability, horizontal scaling, automated cloud infrastructure, and
guaranteed permanent hosting on any provider's free tier.

## Open questions for review

- Confirm the intended initial deployment is a single-user private test,
  a small invited group, or public self-registration. This affects hosting,
  account, and operational decisions.
