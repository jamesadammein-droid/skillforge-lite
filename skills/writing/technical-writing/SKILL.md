---
name: technical-writing
description: Write and edit clear technical documentation — tutorials, how-to guides, reference pages, explanations, runbooks, and release notes. Use when producing or revising docs: reader-first structure, task-oriented steps, runnable examples, consistent terminology, active voice, and accessible formatting, with a final editing pass.
---

# Technical writing

Good technical writing helps a specific reader finish a specific task with as
little friction as possible. Write for the reader's current knowledge, not to
show how much you know.

## When to use

- Writing or revising a guide, tutorial, how-to, reference page, runbook, or
  explanation.
- Turning rough notes, a transcript, or an implementation into user-facing docs.
- Editing docs for clarity, accuracy, or structure.
- Reviewing a documentation PR.

For project READMEs specifically, use `skills/writing/readme-craft/SKILL.md`.
For interface labels, errors, and onboarding copy, use
`skills/writing/ux-microcopy/SKILL.md`. For a spec or proposal, use
`skills/product/spec-writing/SKILL.md`.

## 1. Define the document before drafting

Answer in one short paragraph or notes:

- **Reader:** who are they, what do they already know, what do they need?
- **Goal:** what can they do or understand after reading that they could not
  before?
- **Type:** pick the matching shape — do not mix all four in one page:
  - *Tutorial*: learning by doing, guided steps, guaranteed result.
  - *How-to guide*: solve a specific real-world task; assume competence.
  - *Reference*: lookup information (API, CLI flags, config keys); consistent
    and complete, not narrative.
  - *Explanation*: background, concepts, architecture, trade-offs; read to
    understand.
- **Scope:** what this page covers and what it explicitly does not; link to
  related pages instead of duplicating them.
- **Version/assumptions:** product version, OS/shell, prerequisites, required
  access, and whether commands assume a directory or environment.

## 2. Structure for scanning

- **Title:** specific outcome or topic ("Configure SSO with SAML"), not vague
  ("Authentication stuff").
- **Opening paragraph:** one or two sentences stating what the reader will
  achieve and the prerequisite state. Skip story-style intros.
- **Headings:** descriptive, front-loaded, and in logical order; avoid clever or
  question-only headings. Use one `h1`, then `h2` for main steps/sections and
  `h3` for sub-steps.
- **Steps:** numbered for sequences; one action per step; start each with an
  imperative verb.
- **Examples:** runnable and copy-pasteable; show input and expected output;
  label placeholders clearly (`YOUR_API_KEY`, `<project-id>`) and explain them.
- **Reference tables:** for options, flags, statuses, permissions — consistent
  columns and ordering.
- **Close with:** verification ("You should see…"), next steps, and
  troubleshooting for the most likely failure.

## 3. Write like a person

- Use **active voice** and imperative mood for instructions: "Run the migration"
  rather than "The migration should be run".
- Keep sentences short; one idea per sentence. Prefer everyday words and
  concrete verbs over nominalizations ("use" not "utilize").
- Define jargon and acronyms at first use; use the same term consistently
  afterward (don't rotate synonyms for the same object).
- Use **second person** ("you") for the reader. Refer to the product/team in
  third person consistently.
- Be specific: "within 30 seconds", "at the repository root", "in the
  `config.yml` file" instead of "quickly", "somewhere", "the config".
- Explain *why* when a step is non-obvious or risky; skip filler praise and
  marketing language.
- Be honest about limits, defaults, platform differences, and known caveats.
- Use gender-neutral, inclusive language; avoid idioms that are hard to
  translate or understand across cultures.

## 4. Formatting conventions

- Inline code for file names, paths, commands, flags, field names, and literal
  values. Fenced code blocks with language tags and minimal comments.
- Show commands the reader can actually run from the stated starting point;
  include needed `cd`, environment exports, and expected success output.
- Use consistent list punctuation and capitalisation; don't nest lists deeply.
- Tables for reference data; callout blocks for warnings/prerequisites.
- **Links:** descriptive link text (the destination title or action), never
  "click here". Link to specific sections; check links exist.
- **Images/diagrams:** useful alt text, captions where helpful, and keep them
  current. Don't rely on screenshots alone for critical instructions.
- **Admonitions:** reserve notes/warnings for genuine gotchas and destructive
  operations; too many callouts become noise.

## 5. Verify accuracy

- **Run every command** you can; confirm output, flags, and defaults against the
  current version. If you cannot run something, say so and mark it for review.
- Check prerequisites, permissions, and starting state genuinely lead to the
  expected result.
- Check version applicability (product/API versions, deprecations) and date
  anything time-sensitive.
- Have a reader who matches the audience try the steps when possible.

## 6. Edit pass

After drafting, review once for content and once for language:

1. **Content:** is anything missing for the reader to succeed? Is anything
   off-topic, duplicated, or better linked? Are steps in the right order?
2. **Language:** cut filler ("simply", "just", "obviously", "in order to" →
   "to"). Shorten long sentences. Replace passive constructions. Check
   consistent terminology and formatting. Remove repetition.
3. **Scan test:** read only the title, headings, bold text, and step verbs — do
   they alone convey the procedure?
4. **Proofread:** run available spell/grammar checks, verify links, code
   fences, table rendering, and that no placeholder text remains.

## Templates

### How-to / tutorial skeleton

```markdown
# <Outcome the reader will achieve>

<One or two sentences: what you will do and what you need before starting.>

## Prerequisites
- <version/access/package>

## Steps

### 1. <First action>
<Short explanation.>

```bash
<command>
```

### 2. <Next action>
...

## Verify
<What to run and what success looks like.>

## Troubleshooting
- **<common symptom>** — <cause and fix>.

## Next steps
- <link>
```

### Reference entry skeleton

```markdown
## `<name>`

<One-sentence description of what it does.>

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `field` | string | `null` | What it controls and constraints. |

<Notes on errors, permissions, or version changes.>
```

## Output format

When asked to write or revise docs, return:

1. The complete document (or the specific sections changed).
2. A short list of open questions or facts to verify when something could not
   be confirmed.
3. For edits, a brief summary of what changed structurally vs stylistically.

## Avoid

- Writing from assumed behavior instead of verified behavior.
- Long backstory before the task; burying the steps under theory.
- Copying the same content across tutorials, how-tos, and reference pages.
- Unexplained placeholders, partial commands, or "just configure it" steps.
- Vague words: "simply", "easy", "just", "obviously", "as needed" without
  saying how.
- Chasing trendy style at the cost of precision.

## Done when

- The document has a clear reader, goal, and type-appropriate structure.
- Every command and claim is verified or flagged for verification.
- Headings and steps scan cleanly; terminology and formatting are consistent.
- A final edit pass removed filler and obvious errors.
