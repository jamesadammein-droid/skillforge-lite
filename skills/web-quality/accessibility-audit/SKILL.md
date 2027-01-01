---
name: accessibility-audit
description: Audit a web page, component, or flow against WCAG 2.2 AA. Run automated checks first, then manually verify keyboard access, focus order, screen-reader names, contrast, forms, motion, and target size. Use when reviewing UI code or a live page for accessibility and producing a prioritized, file-referenced findings report.
---

# Accessibility audit

Find real barriers people hit with keyboards, screen readers, magnification, and
reduced-motion settings — then report them clearly enough to fix. Automated
tools catch roughly a third of issues; the rest needs a human-driven walkthrough.

This skill produces an **audit report**, not a certificate of conformance.

## When to use

- A page, component, or flow needs an accessibility review before release.
- A user reports a keyboard, screen-reader, contrast, or focus problem.
- You need an acceptance checklist for an accessibility fix.

Skip when you only need broad design/UX guideline review (beyond the WCAG
audit here) or interface copy changes (`skills/writing/ux-microcopy/SKILL.md`).
Use this skill for a focused, WCAG-referenced audit.

## Workflow

1. **Define scope.** List the URLs, routes, components, or steps under test, the
   browsers/assistive tech assumed, and the target level (default **WCAG 2.2
   AA**). Note anything out of scope.
2. **Run automated checks.** Use whatever is available: axe DevTools or
   `@axe-core/cli`, Lighthouse accessibility category, browser accessibility
   inspector, or a test suite using `jest-axe`/`axe-core`. Record every rule
   violation with selector, impact, and page.
3. **Walk the keyboard path.** From the top of the page, press `Tab` through
   every interactive element. Verify:
   - every control is reachable and operable without a mouse;
   - focus is always visible and never lost behind sticky headers, modals, or
     off-screen;
   - focus order matches visual and reading order;
   - no keyboard trap exists outside a deliberate modal, and `Escape` closes
     overlays;
   - skip links and landmarks let a keyboard user bypass navigation.
4. **Check names, roles, and states.** For each control and image, inspect the
   accessibility tree: does it have a meaningful accessible name, the right
   role, and exposed state (`expanded`, `pressed`, `checked`, `invalid`)? Use
   native elements first; flag ARIA that overrides or contradicts native
   behavior ("ARIA rules": no ARIA is better than bad ARIA).
5. **Verify structure and reading order.** One `h1` per page, headings in
   logical order without skipped levels, landmarks (`header`, `nav`, `main`,
   `footer`) present and unique where needed, lists marked up as lists, tables
   with captions and header cells, and language set on `<html>`.
6. **Test zoom, reflow, and contrast.** At 200% zoom and a 320 CSS px viewport,
   content must remain usable without two-dimensional scrolling (except data
   tables and maps). Check text contrast (4.5:1 normal, 3:1 large) and non-text
   UI/graphics contrast (3:1). Do not rely on color alone.
7. **Inspect forms and errors.** Every input has a persistently visible label
   tied programmatically; required state is exposed; errors are announced,
   described in text, associated with the field, and easy to correct. Check
   autocomplete attributes on identity/contact fields.
8. **Check motion, media, and timing.** Meaningful animation respects
   `prefers-reduced-motion`; nothing flashes more than three times per second;
   auto-playing media can be paused; time limits can be extended; live regions
   are used sparingly and correctly for dynamic updates.
9. **Check target size and pointer use.** Interactive targets meet WCAG 2.2
   target size (at least 24×24 CSS px or sufficient spacing); drag-only actions
   have a single-pointer alternative; no hover-only content.
10. **Re-test with assistive technology when possible.** Try one screen reader
    (NVDA + Firefox/Chrome, VoiceOver + Safari, or Orca + Firefox) on the
    primary flow. If unavailable, say so explicitly in the report.

## Findings table

Report each issue with concrete evidence:

| Field | What to write |
| --- | --- |
| Title | Short, specific: "Icon-only cart button has no accessible name" |
| Severity | Blocker / High / Medium / Low (see below) |
| WCAG reference | Success criterion number and level, e.g. `1.1.1 (A)`, `2.4.7 (AA)`, `2.5.8 (AA)` |
| Location | Page/route + selector or file and line |
| Evidence | What happened, with the exact key press, selector, or screen-reader output |
| Fix | The smallest correct change; prefer native HTML over patched ARIA |
| Retest | How to confirm the fix |

Severity guide:

- **Blocker** — prevents completing a core task with keyboard or screen reader
  (keyboard trap, unlabeled critical control, unreadable dialog).
- **High** — serious barrier with a painful workaround (missing focus
  indicator, unlabelled form field, inaccessible error summary).
- **Medium** — degrades usability or fails a AA criterion without fully
  blocking the task.
- **Low** — polish, best practice, or AAA/forward-looking note.

## Fix guidance

- Prefer semantic HTML (`button`, `a`, `label`, `dialog`, `details`) to ARIA
  patches.
- If a click handler is attached to a `div` or `span`, replace it with a
  `button` or `a`; do not just add `role="button"` and leave keyboard handling
  missing.
- For custom widgets, follow the matching ARIA Authoring Practices pattern
  (tabs, combobox, menu, dialog) completely — half a pattern is often worse
  than none.
- Hide decorative SVGs with `aria-hidden="true"` and `focusable="false"`;
  give meaningful images alt text; use empty `alt=""` for decorative photos.
- Never remove focus outlines without providing an equally visible replacement.
- For dynamic content, manage focus deliberately on route/modal changes and
  announce status updates through an appropriate live region.

## Output format

1. **Scope and method** — pages tested, tools used, assistive tech used or not.
2. **Summary** — counts by severity, and the top three barriers in plain words.
3. **Findings** — one table or subsection per issue using the fields above,
   ordered by severity.
4. **What passed** — a short list of checks that found no issues, so the reader
   knows what was covered.
5. **Limitations** — what was not tested (e.g. no real screen-reader pass, no
   user testing with disabled participants).

## Avoid

- Claiming "WCAG AA compliant" from an automated scan alone.
- Reporting raw tool output without context, location, or a fix.
- Suggesting `role` and `aria-*` patches before trying native HTML.
- Fixing without retesting keyboard and screen-reader behavior.

## Done when

- Every scoped page/flow has been checked against automated, keyboard, semantic,
  contrast, form, motion, and target-size checks.
- Each finding names a location, a WCAG criterion, evidence, and a fix.
- Limitations are stated honestly.
