# NFR-01 — Lightweight application design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [NFR-01](../specs/NFR-01-lightweight-application.md) |
| Requirement | [NFR-01](../requirements/NFR-01-lightweight-application.md) |
| Related designs | [NFR-02](./NFR-02-responsive-and-accessible-use.md), [NFR-05](./NFR-05-modest-python-web-hosting.md), [TECH-STACK](./TECH-STACK.md) |

## 1. Design goal

Keep runtime and deployment requirements aligned with a small, server-rendered
Flask application suitable for a modest single-host environment.

## 2. Runtime boundaries

- Use the approved Flask/Jinja/SQLAlchemy stack and local custom CSS.
- Keep core sign-in, habit, check-in, and progress flows functional without
  JavaScript.
- Use vanilla JavaScript only for progressive enhancement.
- Do not introduce a frontend application shell, build pipeline, CDN,
  background worker, queue, cache, analytics service, paid API, or separate
  database for MVP workflows.
- Prefer native HTML controls and simple CSS over UI/chart packages.

## 3. Dependency policy

Maintain production and development dependency manifests. Pin deployment
versions after verifying host/Python compatibility. Every production
dependency must map to an approved responsibility in TECH-STACK or a reviewed
feature specification. Use pytest and Ruff as development tools.

Review additions for maintenance, deployment, and runtime cost before
including them. Do not install dependencies speculatively.

## 4. Verification and implementation tasks

1. Inventory runtime dependencies and link each to an approved use.
2. Verify core browser flows work with JavaScript disabled.
3. Verify deployment does not require prohibited infrastructure or paid
   external services.
4. Review future dependency changes against this design and update the
   stack documentation when approved.

No absolute bundle, memory, or latency threshold is introduced; measurement
and a threshold require a separate reviewed decision.
