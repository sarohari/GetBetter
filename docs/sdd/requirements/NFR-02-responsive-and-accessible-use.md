# NFR-02 — Support responsive and accessible use

| Field | Value |
|---|---|
| Type | Non-functional |
| Priority | P0 — MVP |
| Status | Draft for review |
| Related requirements | FR-06, FR-08, NFR-01 |

## Requirement

The application shall support the core tracking workflows on mobile and
desktop browsers and shall provide usable keyboard and assistive-technology
access.

## Rationale

Users may check habits throughout the day from different devices. A modern
interface must remain usable without depending on a particular screen size,
mouse, or color perception.

## Scope and constraints

- Core pages reflow for narrow and wide viewports without requiring
  horizontal scrolling for ordinary content.
- Interactive controls have visible labels or accessible names.
- Core actions can be reached and activated using a keyboard.
- Focus is visible while navigating interactively.
- Text and status are not communicated by color alone.
- Forms, validation feedback, and page structure use appropriate semantic
  markup.

## Acceptance criteria

1. Given a narrow mobile viewport, when the user opens today's view and
   records a check-in, then the workflow is usable without horizontal
   scrolling.
2. Given keyboard-only input, when the user navigates the core pages, then
   they can reach and activate the primary controls and identify current
   focus.
3. Given a completion state, when it is presented, then its meaning is
   conveyed with text or an accessible label in addition to visual styling.
4. Given form validation feedback, when assistive technology reads the form,
   then the feedback is associated with the relevant input.

## Out of scope

Formal certification to a specific accessibility standard. The detailed
specification should identify the target standard and testing approach.
