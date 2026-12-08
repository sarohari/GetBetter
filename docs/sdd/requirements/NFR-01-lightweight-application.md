# NFR-01 — Keep the application lightweight

| Field | Value |
|---|---|
| Type | Non-functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | NFR-02, NFR-05 |

## Requirement

The MVP shall use a lightweight implementation and avoid dependencies or
services that are not needed for its core habit-tracking workflows.

## Rationale

The product should be straightforward to build, operate, and host on a modest
free or low-cost Python web-hosting plan.

## Scope and constraints

- Prefer server-rendered pages and standard web technologies for the initial
  version.
- Use client-side scripting only where it materially improves the core user
  experience.
- Do not require a separate paid database, queue, cache, analytics service,
  or third-party API for core operation.
- Avoid heavy charting or UI dependencies unless an approved requirement
  cannot reasonably be met without them.

## Acceptance criteria

1. All P0 workflows can be completed without a paid third-party service.
2. A user can load, create, and update core tracker data without relying on a
   JavaScript-only application shell.
3. Every production dependency has a documented purpose in the implementation
   specification or dependency manifest.

## Out of scope

An absolute bundle-size or memory limit. Such limits should be selected only
if hosting or performance testing shows they are needed.
