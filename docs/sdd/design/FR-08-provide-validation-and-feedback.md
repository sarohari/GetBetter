# FR-08 — Provide validation and feedback design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [FR-08](../specs/FR-08-provide-validation-and-feedback.md) |
| Requirement | [FR-08](../requirements/FR-08-provide-validation-and-feedback.md) |
| Related designs | [FR-02](./FR-02-create-a-habit.md), [FR-03](./FR-03-manage-a-habit-lifecycle.md), [FR-05](./FR-05-record-and-correct-check-ins.md), [FR-06](./FR-06-view-habits-due-today.md), [FR-07](./FR-07-review-progress.md) |

## 1. Design goal

Apply consistent, accessible validation and action feedback to all core
forms without hiding failures or showing success before a transaction commits.

## 2. Shared presentation contract

Use Flask-WTF field errors for validation and Flask flash messages for
post/redirect/get feedback. Render messages in the shared Jinja base layout
with visible text and appropriate semantics. For field errors:

- retain safe submitted values;
- associate each error with its input via `aria-describedby`;
- provide visible labels and plain-language correction guidance;
- rely on Jinja autoescaping;
- never communicate state by color alone.

Do not add a generic abstraction that obscures per-form validation. Extract a
small shared template partial only if it matches existing template patterns.

## 3. Write-result rules

For create, edit, lifecycle, check-in, undo, and deletion:

1. Validate input and authorization.
2. Perform the database operation.
3. Commit or roll back.
4. Only after commit, flash success and redirect/render committed state.

Validation, CSRF, ownership, transition, and storage failures must not produce
success styling or success messages. Database errors are logged server-side
without secrets/private payloads and rendered with a recoverable generic
message. Never display SQL or stack traces.

## 4. Empty states and language

Distinguish empty data from loading and query failure. Provide concise
next-step actions where useful. Progress text follows NFR-06: factual and
supportive, no failure, grade, streak-loss, or shame language.

## 5. Accessibility and focus

Ensure feedback appears in reading order and is visually identifiable.
Preserve focus or move it to the error summary when appropriate to the
existing navigation pattern. Verify keyboard-only operation and narrow
viewport rendering. Do not require JavaScript for feedback.

## 6. Verification

Exercise invalid forms, safe value preservation, successful committed
actions, simulated storage failures, CSRF rejection, ownership denial,
distinct empty states, and screen-reader/keyboard reading order. Assert no
failure response contains success indicators.

## 7. Implementation tasks

1. Define shared base-layout feedback region and semantic conventions.
2. Align existing forms with field-level error associations and safe value
   preservation.
3. Align post/redirect/get success and recoverable storage failure behavior.
4. Add focused template/client tests and manual keyboard/narrow viewport
   checks.

## 8. Out of scope

Support chat, configurable notification preferences, and diagnostic
reporting UI.
