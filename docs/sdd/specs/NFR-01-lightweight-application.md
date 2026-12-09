# NFR-01 - Keep the application lightweight

| Field | Value |
|---|---|
| Type | Non-functional specification |
| Status | Approved for implementation |
| Implements | [NFR-01](../requirements/NFR-01-lightweight-application.md) |
| Related requirements | [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md), [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | MVP dependency and runtime footprint |

## 1. Purpose

Ensure the MVP implementation remains practical for a modest Python host and
does not introduce infrastructure or dependencies that are unnecessary for
core tracking workflows.

## 2. Architecture constraints

- Prefer Flask, Jinja, server-rendered HTML, and minimal CSS and vanilla JavaScript.
- Core workflows operate without a JavaScript application shell.
- Do not require a separate frontend framework or build system.
- Do not require containers, background workers, task queues, caches, paid
  databases, analytics, CDNs, or third-party APIs.
- Do not add heavy charting or UI libraries unless a future approved
  requirement cannot reasonably be met without them.

## 3. Dependency management

- Maintain a production dependency manifest and a separate development/test
  dependency manifest.
- Pin exact maintained versions after compatibility is confirmed for the target
  Python and hosting runtime.
- Every production dependency must have a documented purpose in this
  specification or `TECH-STACK.md`.
- Use pytest and Ruff for testing and quality tooling as development
  dependencies.
- Keep browser libraries local or avoid them when native HTML and CSS suffice.

## 4. Verification

1. Complete authentication, create, edit, lifecycle, check-in, due-today,
   and progress workflows on a conventional Flask server.
2. Complete core workflows with JavaScript disabled.
3. Inspect the dependency manifest and verify each runtime package maps to an
   approved stack component or explicit feature requirement.
4. Verify core operation does not require paid third-party services.

## 5. Out of scope

Absolute bundle, memory, or latency limits; those require measured hosting
needs and a separately reviewed change.
