---
name: writing
description: Route writing work in Skillforge Lite — technical documentation, project READMEs, and user-interface microcopy. Load when the deliverable is prose that helps people understand, run, or use software.
---

# Writing bundle

Open this bundle when the deliverable is **written text for users or
developers** — documentation, a README, or interface copy. Pick the one skill
that matches the audience, then open its `SKILL.md`.

## Decision table

| Task | Primary skill | Skill file |
| --- | --- | --- |
| Write or revise tutorials, how-to guides, reference pages, explanations, runbooks, or release notes | `technical-writing` | `skills/writing/technical-writing/SKILL.md` |
| Write or rewrite a project README that gets someone to a working first result | `readme-craft` | `skills/writing/readme-craft/SKILL.md` |
| Write buttons, labels, navigation, empty states, errors, confirmations, onboarding, and form hints | `ux-microcopy` | `skills/writing/ux-microcopy/SKILL.md` |

## Skill notes

### `skills/writing/technical-writing/SKILL.md`

- **Use when:** producing or revising docs. Reader-first structure,
  task-oriented steps, runnable examples, consistent terminology, active
  voice, and a final editing pass.
- **Skip when:** the deliverable is a project README (`readme-craft`) or
  in-product copy (`ux-microcopy`).

### `skills/writing/readme-craft/SKILL.md`

- **Use when:** creating a README for a new project or fixing a stale, bloated,
  or vague one.
- **Covers:** a specific one-line promise, verified quickstart, install and
  configuration reference, usage examples, troubleshooting, contributing, and
  license.

### `skills/writing/ux-microcopy/SKILL.md`

- **Use when:** naming controls, rewriting confusing UI text, improving error
  recovery, or making an interface's voice consistent across a flow.
- **Note:** keep error messages specific about what happened and what to do
  next.

## Overlap resolution

- `technical-writing` vs `readme-craft`: technical writing covers docs
  generally; README craft owns the project front page and its zero-to-first-
  result quickstart.
- `ux-microcopy` vs `technical-writing`: microcopy is short, in-product text;
  technical writing is longer-form documentation. Use `ux-microcopy` for UI
  strings even inside a docs task.

## License

All three skills are original, MIT-licensed work; each folder ships its own
`LICENSE` file.
