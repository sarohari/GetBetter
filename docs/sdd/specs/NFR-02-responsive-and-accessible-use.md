# NFR-02 - Support responsive and accessible use

| Field | Value |
|---|---|
| Type | Non-functional specification |
| Status | Approved for implementation |
| Implements | [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md) |
| Related requirements | [FR-06](../requirements/FR-06-view-habits-due-today.md), [FR-08](../requirements/FR-08-provide-validation-and-feedback.md), [NFR-01](../requirements/NFR-01-lightweight-application.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | Mobile and desktop core workflows and keyboard/assistive-technology access |

## 1. Purpose

Define the responsive and accessible implementation baseline for all core
server-rendered pages.

## 2. Responsive behavior

- Use mobile-first CSS and reflow ordinary content at narrow and wide widths.
- Do not require horizontal scrolling for core forms, lists, buttons, or
  progress status.
- Keep system fonts or locally served CSS without third-party runtime assets.
- Controls have touch-friendly spacing and visible text or accessible names.
- Page structure remains usable when JavaScript is unavailable.

## 3. Semantic HTML

- Use landmarks, headings, labels, lists, and forms appropriate to the page.
- Associate form inputs with visible labels.
- Associate field errors with relevant inputs through `aria-describedby` or
  equivalent semantics.
- Provide visible text or accessible labels for completed, incomplete, due,
  paused, and archived states.
- Do not rely on color alone to communicate status or validation.

## 4. Keyboard and focus

- Every primary action is reachable and activatable by keyboard.
- Interactive controls show a visible focus indicator.
- Native controls and links follow normal browser keyboard behavior.
- Success and error feedback is readable after navigation or redirection.
- The deletion confirmation provides keyboard-accessible confirm and cancel
  controls.

## 5. Verification

1. Test the tracker at a narrow mobile viewport and verify check-in and undo
   without horizontal scrolling.
2. Navigate sign-in, create, edit, lifecycle, progress, and check-in pages
   using keyboard-only input.
3. Verify visible focus on links and controls.
4. Verify complete/incomplete text or accessible labels accompany visual state.
5. Verify validation feedback is associated with the relevant input and
   announced in the assistive-technology reading order.

This specification establishes WCAG 2.2 AA as the implementation test target
without claiming formal certification.
