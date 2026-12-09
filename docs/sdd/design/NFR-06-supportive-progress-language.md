# NFR-06 — Supportive progress language design

| Field | Value |
|---|---|
| Type | Implementation design |
| Status | Ready for task decomposition |
| Specification | [NFR-06](../specs/NFR-06-supportive-progress-language.md) |
| Requirement | [NFR-06](../requirements/NFR-06-supportive-progress-language.md) |
| Related designs | [FR-06](./FR-06-view-habits-due-today.md), [FR-07](./FR-07-review-progress.md), [FR-08](./FR-08-provide-validation-and-feedback.md) |

## 1. Design goal

Keep tracker and progress wording factual, neutral, and non-punitive without
introducing streaks, grades, competition, or behavioral-health claims.

## 2. Wording conventions

Use reusable, concise phrases for:

- weekly count: `X of Y completions this week`;
- incomplete date: `Not complete today` or `No completion recorded`;
- empty period: `No completions recorded in the last 7 days`;
- completed state: `Complete` or equivalent factual wording.

Do not call users/habits failures, weak, perfect, behind, or unsuccessful.
Do not warn that a streak is lost. Distinguish no activity from application
errors.

## 3. Rendering and review

Keep wording as visible text and accessible labels, not color-only signals.
Templates should render states supplied by the server and avoid embedding
motivational judgments in progress calculations.

Review due-today, history, empty states, validation, and success messages.
Search templates and message catalogs for punitive terms and manually review
surrounding context to avoid false confidence from a word search alone.

## 4. Verification and tasks

Test/inspect incomplete daily history, unfinished weekly progress, empty
history, and errors. Add a lightweight language review checklist to UI
changes. No automated lexicon package is required.

Personalized coaching, automated motivational messaging, streaks, loss
warnings, and behavioral-health claims remain out of scope.
