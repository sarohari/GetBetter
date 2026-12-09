# Task — Implement shared validation and feedback behavior

| Field | Value |
|---|---|
| Type | Cross-cutting implementation task |
| Status | Ready |
| Design | [FR-08 design](../design/FR-08-provide-validation-and-feedback.md) |
| Specification | [FR-08](../specs/FR-08-provide-validation-and-feedback.md) |
| Requirement | [FR-08](../requirements/FR-08-provide-validation-and-feedback.md) |

## Objective

Standardize accessible field errors, post/redirect/get success messages,
empty states, and recoverable failures across core workflows.

## Prerequisites

- [MVP technology stack foundation](./TECH-STACK.md)
- Implement alongside feature forms/routes; no feature-specific task is
  otherwise blocked by this task.

## Work items

- [ ] Add a shared base-template feedback region with visible text and
  semantic reading order.
- [ ] Establish field error associations using visible labels and
  `aria-describedby` or equivalent.
- [ ] Preserve safe submitted values and use Jinja autoescaping.
- [ ] Ensure all mutation success messages occur only after database commit.
- [ ] Ensure write failures roll back, display recoverable failure, and never
  display success styling.
- [ ] Distinguish empty data states from loading and errors.
- [ ] Ensure error handling/logging excludes SQL, stack traces, credentials,
  and private records.
- [ ] Align language and status rendering with NFR-06 and NFR-02.

## Acceptance criteria

1. Invalid fields have visible, corrective, input-associated messages.
2. Successful mutations display feedback only after commit and render
   committed state.
3. CSRF, ownership, validation, and database failures never look successful.
4. Empty states are distinct from failures.
5. Errors preserve safe input and never reveal secrets/private records.
6. Feedback is available by keyboard and assistive-technology reading order
   without requiring JavaScript.

## Verification

Test representative invalid and valid form submissions, storage rollback,
CSRF and ownership denial, and empty states. Manually inspect focus and
reading order across sign-in, forms, tracker, and progress.

## Out of scope

Support chat, configurable notification preferences, and diagnostic
reporting UI.
