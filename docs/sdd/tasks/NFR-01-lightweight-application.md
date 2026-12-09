# Task — Enforce the lightweight application footprint

| Field | Value |
|---|---|
| Type | Cross-cutting quality task |
| Status | Ready |
| Design | [NFR-01 design](../design/NFR-01-lightweight-application.md) |
| Specification | [NFR-01](../specs/NFR-01-lightweight-application.md) |
| Requirement | [NFR-01](../requirements/NFR-01-lightweight-application.md) |

## Objective

Keep the MVP within the approved server-rendered Flask architecture and
prevent dependencies or infrastructure outside the reviewed scope.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)

## Work items

- [ ] Review production dependencies and document each approved purpose.
- [ ] Keep core authentication, habit, check-in, and progress flows usable
  without JavaScript.
- [ ] Use native controls, local CSS, and optional vanilla JavaScript rather
  than a frontend framework/build system.
- [ ] Confirm no feature requires containers, workers, queues, caches,
  analytics, external APIs/CDNs, or paid database services.
- [ ] Record any proposed dependency/infrastructure exception as a separate
  reviewed architecture change before adoption.

## Acceptance criteria

1. Runtime dependencies map to TECH-STACK or an approved feature design.
2. Core flows work with JavaScript disabled.
3. Application operation does not require the excluded infrastructure or
   paid third-party services.
4. No unnecessary UI/charting library or frontend build system is added.

## Verification

Inspect dependency manifests and configuration; run core browser workflows
with JavaScript disabled; review deployment assumptions against the design.

## Out of scope

Absolute latency, memory, or bundle-size thresholds; no measurements or
thresholds are defined by the spec.
