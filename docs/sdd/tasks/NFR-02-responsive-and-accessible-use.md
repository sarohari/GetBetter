# Task — Implement responsive and accessible core pages

| Field | Value |
|---|---|
| Type | Cross-cutting UI task |
| Status | Ready |
| Design | [NFR-02 design](../design/NFR-02-responsive-and-accessible-use.md) |
| Specification | [NFR-02](../specs/NFR-02-responsive-and-accessible-use.md) |
| Requirement | [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md) |

## Objective

Apply a shared responsive and accessible baseline to all core server-rendered
flows.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- Coordinate with sign-in and feature page implementation tasks.

## Work items

- [ ] Add mobile-first local CSS tokens and reusable layout/control/focus
  styles.
- [ ] Use system fonts and avoid third-party runtime assets.
- [ ] Ensure landmarks, heading hierarchy, labels, lists, and forms use
  semantic HTML.
- [ ] Associate errors/help with inputs and provide text/accessible labels
  for all statuses.
- [ ] Ensure primary actions are keyboard-operable with visible focus.
- [ ] Reflow core pages without ordinary horizontal scrolling on narrow
  viewports.
- [ ] Keep sign-in, creation, lifecycle, check-in, and progress usable without
  JavaScript.

## Acceptance criteria

1. Core forms, lists, controls, and status content reflow at mobile and
   desktop widths without horizontal scrolling.
2. Every form control has an associated visible label; errors identify the
   relevant control.
3. State and validation are not communicated by color alone.
4. Keyboard-only operation exposes visible focus and reaches all primary
   actions.
5. Core flows remain usable without JavaScript.
6. WCAG 2.2 AA is treated as a test target without claiming certification.

## Verification

Manually test sign-in, create/edit, lifecycle/delete confirmation, tracker,
and progress at narrow and wide viewport sizes and with keyboard-only input.
Inspect accessible names, error associations, and reading order.

## Out of scope

Formal accessibility certification and third-party runtime UI assets.
