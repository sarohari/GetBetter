# FR-06 - View habits due today

| Field | Value |
|---|---|
| Type | Functional specification |
| Status | Approved for implementation |
| Implements | [FR-06](../requirements/FR-06-view-habits-due-today.md) |
| Related requirements | [FR-01](../requirements/FR-01-account-access-and-data-isolation.md), [FR-04](../requirements/FR-04-set-a-habit-schedule-and-target.md), [FR-05](../requirements/FR-05-record-and-correct-check-ins.md), [FR-08](../requirements/FR-08-provide-validation-and-feedback.md), [NFR-02](../requirements/NFR-02-responsive-and-accessible-use.md), [NFR-03](../requirements/NFR-03-protect-personal-data.md), [NFR-05](../requirements/NFR-05-modest-python-web-hosting.md) |
| Stack | [MVP technology stack](./TECH-STACK.md) |
| Scope | MVP authenticated due-today tracker view and completion controls |

## 1. Purpose

Define the Flask view that presents the signed-in user's active habits due
on the configured application date. The view combines active lifecycle state,
daily or weekly schedule, current-week check-ins, and available check-in
actions in one server-rendered page.

## 2. Entry and access

- Serve the private tracker view at `GET /`.
- The view may also be routed at `/today` if `/` remains a public or redirect
  entry page. The implementation must provide one clear primary due-today
  route.
- Protect the view with Flask-Login. A signed-out request redirects to sign-in
  and must not reveal habit or check-in data.
- Query habits and check-ins only for `current_user.id`. Never accept an owner
  ID or list of habit IDs from the browser as record authority.
- Render the page with Jinja and semantic HTML. It must work without
  JavaScript.
- All state-changing completion controls on the page use POST and Flask-WTF
  CSRF validation.

## 3. Due-today definition

An owned habit appears in today's view only when all applicable conditions
are true:

1. Lifecycle status is `active`.
2. The schedule is valid.
3. For a daily habit, the habit is due on the configured current date.
4. For a weekly-target habit, distinct check-ins in the current
   Monday-Sunday week have not reached the persisted target.

A habit that is paused or archived is never due.

No custom selected weekdays or schedule-day override exists in the MVP. Daily
and weekly-target schedules must use the one date and timezone rule defined
by FR-04 and FR-05.

## 4. Daily habits

For an active daily habit:

- It is included even when it is already complete today.
- It is marked complete only when exactly one check-in exists for the habit
  and configured current date.
- A missing today check-in is marked incomplete.
- The view includes a visible complete action for an incomplete daily habit.
- The view includes a visible undo action for a complete daily habit.

No missed daily date is shown as a failure or score. Missed dates may remain
ordinary incomplete dates in history.

## 5. Weekly-target habits

For an active weekly-target habit:

- Count distinct check-in dates in the current Monday-Sunday period only.
- Show the count and target for the current week.
- Include the habit when the count is below the target.
- Omit the habit for the remainder of the week once the count reaches or
  exceeds the target.
- Do not count a second completion attempt on the same date twice.
- Display progress text such as `2 of 3 completions this week`, together
  with an accessible label or semantic text.
- If incomplete and not complete today, provide a complete action for today.
- If complete today and the target is not yet met by the end of the view
  calculation, provide an undo action for today's check-in.

A weekly habit may be omitted before today is complete if earlier dates this
week already met the target.

## 6. Completion state

Each due habit row exposes one of these states:

| State | Meaning | Available action |
|---|---|---|
| Incomplete today | No check-in for today's configured date | Complete for today |
| Complete today | One check-in exists for today's date | Undo today's completion |

The interface must communicate state with text or an accessible label in
addition to styling. It must not rely on color alone.

The tracker must reflect committed database state after a check-in or undo.
The normal POST action redirects back to the same private tracker or renders
it again after the transaction commits.

## 7. View data and ordering

- Load active habits owned by the authenticated user.
- Filter paused and archived habits server-side.
- Build a daily complete/incomplete state by matching the configured current
  date.
- Build weekly progress from unique current-week check-in dates.
- Preserve a stable, readable ordering. Recommended ordering is creation
  name or creation date, but no client list controls are required.
- Do not load or render another user's habits or check-ins.
- Render no private or sensitive data in public or signed-out responses.

The server is the source of truth for inclusion, count, target, and completion
state. The browser must not infer whether a habit is due or due to be hidden.

## 8. Empty states

The page distinguishes:

- No active habits: explain that no habits are active and offer a link to
  create a habit.
- No habits due today while active habits exist: explain that no active
  daily habits or unfinished weekly targets are due today.
- Data or query failure: show a clear recoverable error, not an empty-state
  success message.

An empty state is visible text and not only an empty visual area.

## 9. Failure and feedback behavior

- Invalid habit or check-in data must not produce a success message.
- A failed check-in or undo operation remains recoverable and does not discard
  tracker data unexpectedly.
- Database query or write failures return clear user-facing feedback and do
  not expose SQL, stack traces, credentials, or private records.
- After a successful check-in or undo, FR-08 requires visible confirmation.
- Status is not communicated by color alone.

## 10. Responsive and accessible rendering

- Use semantic headings and lists or equivalent semantic page structure.
- Reflow for narrow mobile and wide desktop viewports without ordinary
  horizontal scrolling.
- Give complete and undo controls visible labels or accessible names.
- Associate validation and feedback text with the relevant action.
- Preserve visible keyboard focus.
- Core check-in and undo actions remain usable with keyboard-only input.
- The page must remain usable when JavaScript is unavailable.

## 11. Verification cases

Run these checks with pytest and the Flask test client using an isolated test
SQLite database.

1. Open today's view with owned active daily and weekly-target habits and
   verify both applicable habit types appear with status.
2. Complete an owned daily habit today and verify it is shown complete.
3. Undo today's daily completion and verify it is shown incomplete.
4. Verify a paused habit is omitted from today's view.
5. Verify an archived habit is omitted from today's view.
6. Verify a deleted habit and its check-ins are not included.
7. Verify a user with no active habits sees a create-habit empty state.
8. Verify a user with active habits but no unfinished due items sees a clear
   no-habits-due state.
9. Verify a weekly target of 3 shows `0 of 3`, `1 of 3`, or the matching
   current count until the target is met.
10. Verify a met weekly target is omitted from today's view for the remainder
    of the current Monday-Sunday week.
11. Verify a completed date in the prior week does not count toward the
    current week's target.
12. Submit duplicate completion attempts for today's date and verify the view
    still shows one complete state and no double count.
13. Verify one account's habits and check-ins are absent from another
    account's tracker.
14. Sign out and verify private tracker data redirects or is not disclosed.
15. Render on a narrow viewport and verify controls and text remain usable
    without horizontal scrolling.
16. Navigate with keyboard-only input and verify primary controls and focus
    are usable and identifiable.

## 12. Out of scope

Calendar navigation, configurable dashboard widgets, notifications,
calendar integrations, analytics, advanced charts, and configurable due
rules.
