---
name: ux-microcopy
description: Write clear, human interface copy — buttons, labels, navigation, empty states, error messages, confirmations, onboarding, notifications, and form hints. Use when naming controls, rewriting confusing UI text, improving error recovery, or making an interface's voice consistent across a flow.
---

# UX microcopy

Microcopy is how the product talks to the user at the exact moment they act.
Make it specific, brief, and useful: say what a control does, what happened, and
what to do next. Clarity beats cleverness.

## When to use

- Writing or rewriting labels, buttons, headings, helper text, empty states,
  errors, confirmations, toasts, or onboarding.
- A flow has vague, inconsistent, or blame-y copy.
- Auditing a product's interface voice across screens.

For longer docs, use `skills/writing/technical-writing/SKILL.md`. For
accessibility semantics behind labels and errors, pair with
`skills/web-quality/accessibility-audit/SKILL.md`. For product requirements and
acceptance criteria, use `skills/product/spec-writing/SKILL.md`.

## 1. Establish context

Before writing a string, know:

- **User goal:** what is the person trying to do right now?
- **Moment:** first-run, routine action, waiting, error, success, destructive
  action, permission problem?
- **Consequence:** can this lose data, cost money, or notify others? Then be
  explicit.
- **Audience and product voice:** formal or casual, technical or general,
  existing terms the product uses for objects and actions.
- **Constraints:** length, localization, screen-reader behavior, platform
  conventions (iOS/Android/web), truncation.

Check existing copy in the product for vocabulary. Use the same word for the
same thing everywhere; do not introduce synonyms in the interface.

## 2. Writing principles

- **Specific verbs over generic ones.** "Save changes" / "Create project" /
  "Delete 3 files" rather than "Submit", "OK", "Go", or "Yes".
- **Front-load the important word.** Labels and headings start with what
  matters; scanning users read the first words.
- **Second person, active voice.** "You can edit this later" rather than "This
  will be editable".
- **Plain language.** Short words, short sentences, no jargon the user would not
  use, no internal implementation terms. Expand acronyms unless users know them.
- **One idea per sentence.** Cut filler ("Please", "Sorry", "Oops", "Simply",
  "Just") except where it serves a real purpose (e.g. a brief apology only when
  the product caused real inconvenience).
- **Consistency.** Same label for the same action across screens; sentence case
  for UI text (unless the product uses title case consistently); consistent
  punctuation (no periods on labels and short toasts).
- **Never blame the user.** "The connection timed out. Try again." not "You
  entered invalid input" or "Illegal operation".
- **Don't overpromise.** Say only what the system actually does.
- **Make states explicit.** Empty states say why it's empty and offer the next
  action; loading says what's happening when it takes time; success says what
  happened and what to do next; disabled controls explain why nearby.
- **Numbers and data:** show units, exact counts when known, and explicit
  consequences ("Delete 3 files permanently?").

## 3. Key patterns

### Buttons and actions

- Use a verb that names the result: "Create account", "Send invite",
  "Download report".
- Destructive actions name the object and consequence: "Delete workspace",
  not "Yes"; pair with a clear confirmation title and keep safe cancel
  prominent.
- Primary action text should differ from the modal title where possible so
  screen-reader users hear both clearly.
- Avoid "OK"/"Submit" except in generic platform dialogs where no better verb
  fits.

### Labels, placeholders, and helper text

- Every field needs a persistent label; placeholders are examples or format
  hints, never the label.
- Helper text explains format or why the info is needed *before* the user
  fails: "We use this for receipts. We won't email you marketing."
- Optional/required state is explicit and consistent.

### Error messages

Use a three-part formula:

1. **What happened** (plain language, specific).
2. **Why** (if known and helpful, without internal codes).
3. **How to fix it** (the next action).

Show errors next to the field or at the top of the form with links to fields;
preserve entered data; announce them to assistive tech. Avoid error codes as
the only explanation; if a code is useful for support, keep it secondary.

| Instead of | Write |
| --- | --- |
| "Invalid input" | "Enter a date in the format YYYY-MM-DD." |
| "Error 500" | "We couldn't save your changes because the server is unavailable. Your draft is still here — try again in a minute." |
| "Password must meet requirements" | "Password needs at least 12 characters, including a number." |
| "Payment failed" | "Your card was declined by the bank. Check the card details or try another card." |

### Confirmation dialogs and destructive actions

- Title names the decision: "Delete project 'Website refresh'?"
- Body states exact consequence and irreversibility, including related items.
- Confirm button repeats the action verb ("Delete project"), cancel stays clear
  ("Keep project" or "Cancel").
- For high-risk bulk actions, require confirmation that matches risk (type a
  name only when truly irreversible and important); do not use dark patterns to
  steer users into destructive choices.

### Empty states

- Say what would appear here, why it is empty, and the one primary next action.
  Example: "No invoices yet. Invoices appear here once you bill a client." +
  "Create invoice".
- Distinguish first-use empty from filtered/search empty ("No results for
  'xyz'. Clear filters.") and from no-permission or error states.

### Notifications and toasts

- Lead with the outcome, keep to one line where possible, include an action if
  one is useful ("View", "Undo") and auto-dismiss only non-critical messages.
- Errors that need action should persist or live in page context, not vanish in
  a toast.

### Onboarding and permissions

- Explain value and next step in concrete terms; avoid showing every feature at
  once.
- Permission prompts say what will be accessed and why, right before the system
  prompt, not in generic terms.

## 4. Accessibility and localization

- Write accessible names that stand alone: screen-reader users hear the button
  without surrounding visual context. Avoid "more", "learn more", "click here"
  without an object ("Learn more about billing").
- Error text is programmatically associated with its field and not conveyed by
  color or icon alone.
- Don't rely on word order, all caps, or text inside images; avoid abbreviations
  and culture-specific idioms that translate badly.
- Leave room for translated strings (typically 30–40% longer); avoid
  concatenating fragments ("You have " + n + " messages") — use full template
  messages with plural forms.
- Use sentence case rather than all caps; all caps is harder to read and can be
  read letter-by-letter by some screen readers.

## 5. Review pass

- [ ] Does every label, button, and heading use the product's real terms?
- [ ] Are actions named by outcome, with destructive ones explicit?
- [ ] Do errors say what happened, why, and how to fix — without blame?
- [ ] Do empty/loading/success/permission states each say the right next step?
- [ ] Is the tone consistent across the flow? Any "Oops/Sorry/Please" left
      where it adds no meaning?
- [ ] Do accessible names stand alone out of context?
- [ ] Any unlocalizable concatenation, all caps, or truncation risk?
- [ ] Checked on narrow screens / long strings if UI is available.

## Output format

When rewriting copy, provide a table:

| Location / screen | Current | Proposed | Why |
| --- | --- | --- | --- |

Then list any open questions (product facts, voice constraints, character
limits) and any strings that need plural/i18n treatment.

## Avoid

- Cute, vague, or generic buttons ("Submit", "Let's go!", "Continue" as the
  only label when the action is concrete).
- Error copy that leaks stack traces, status codes, or internal identifiers.
- Blaming the user or using double negatives.
- Tooltips/placeholders as the only explanation of a required field.
- Dark patterns: confusing confirmations, hidden costs, guilt-tripping
  decline options, forced continuity.

## Done when

- Every changed string names a concrete action or state, fits the flow, and
  sounds like the same product.
- Errors and destructive actions state exact consequences and recovery steps.
- Accessible names and localization risks are handled.
