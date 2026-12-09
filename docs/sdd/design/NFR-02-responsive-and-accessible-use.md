# NFR-02 — Responsive and accessible use design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [NFR-02](../specs/NFR-02-responsive-and-accessible-use.md) |
| Requirement | [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md) |
| Related designs | [FR-02](./FR-02-create-a-habit.md), [FR-06](./FR-06-view-habits-due-today.md), [FR-08](./FR-08-provide-validation-and-feedback.md) |

## 1. Design goal

Set shared HTML and CSS implementation rules so core server-rendered workflows
reflow across viewports and are operable with keyboard and assistive
technology.

## 2. Layout and styles

Use mobile-first local CSS and system fonts. Define shared spacing, colors,
typography, content width, button/input, and focus styles in the base
stylesheet. Prefer fluid sizing and wrapping layouts over fixed-width content.
Core forms, lists, actions, and progress states must not require horizontal
scrolling at narrow viewports.

Keep controls comfortably spaced and ensure visible text or accessible names.
Do not load third-party runtime assets. Preserve basic usability when styles
or JavaScript are unavailable.

## 3. Semantic and accessible markup

- Use landmarks, logical heading hierarchy, lists, forms, and native controls.
- Associate every input with a visible label.
- Associate errors/help text using `aria-describedby` or equivalent.
- Show complete, incomplete, due, paused, and archived states with text or
  accessible names, never color alone.
- Give every primary action a keyboard-reachable and activatable control.
- Preserve a visible focus indicator.
- Use POST forms for state changes and keep core flows JavaScript-independent.

## 4. Verification plan

At narrow mobile and wide desktop viewports, inspect sign-in, create/edit,
tracker, lifecycle confirmation, and progress. Run keyboard-only navigation
through each core flow and inspect focus visibility. Verify labels/error
associations and reading order with assistive technology or an accessibility
tree. Check that ordinary page content has no horizontal overflow.

Treat WCAG 2.2 AA as the test target only; do not claim formal certification.

## 5. Implementation tasks

1. Establish shared semantic base template and mobile-first CSS tokens.
2. Apply accessible form/status patterns to each core page.
3. Add responsive and keyboard checks to feature acceptance.
4. Run automated accessibility checks where already supported and manually
   verify assistive-technology reading order.
