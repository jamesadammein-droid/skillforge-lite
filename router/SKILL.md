---
name: router
description: Entry point for Skillforge Lite — route web quality, engineering, writing, and product work to the right category bundle and single MIT skill file. Read this first, then open one bundle and one skill only.
---

# Skillforge Lite router

Skillforge Lite is a small public, MIT-only collection of 16 agent skills in
four categories. It is built for **progressive disclosure**:

```
router  →  category bundle  →  one skill's SKILL.md
```

Read this file, open one bundle, then open the single skill that matches the
task. Never load the whole repository.

## Categories

| If the task is about … | Open this bundle |
| --- | --- |
| Accessibility audits, web performance budgets, SEO metadata, or frontend test strategy | `bundles/web-quality/SKILL.md` |
| Reviewing code, debugging, Git hygiene, API design, security review, database migrations, or dependency upgrades | `bundles/engineering/SKILL.md` |
| Technical documentation, READMEs, or interface microcopy | `bundles/writing/SKILL.md` |
| Writing specs or triaging issues and feature requests | `bundles/product/SKILL.md` |

## Quick forks

- **A pull request needs review** → `skills/engineering/code-review-checklist/SKILL.md`.
  If it touches auth, input handling, secrets, or user data, follow with
  `skills/engineering/security-basics-review/SKILL.md`.
- **Something is broken** → `skills/engineering/debugging-playbook/SKILL.md`.
  If it is a performance problem, pair it with
  `skills/web-quality/web-performance-budget/SKILL.md`.
- **The task is a schema or API change** → `skills/engineering/db-migration-safety/SKILL.md`
  or `skills/engineering/api-design-review/SKILL.md` first, then
  `skills/engineering/code-review-checklist/SKILL.md`.
- **An idea needs to become a plan** → `skills/product/spec-writing/SKILL.md`.
  **An incoming bug report or request needs a decision** →
  `skills/product/issue-triage/SKILL.md`.
- **A page needs quality checks** → start with
  `skills/web-quality/accessibility-audit/SKILL.md`,
  `skills/web-quality/seo-metadata/SKILL.md`, or
  `skills/web-quality/frontend-testing/SKILL.md` depending on the problem.
- **Documentation or UI text is needed** → `skills/writing/technical-writing/SKILL.md`,
  `skills/writing/readme-craft/SKILL.md`, or
  `skills/writing/ux-microcopy/SKILL.md`.

## Rules

- **Open one skill at a time.** Each `SKILL.md` is the complete operating
  procedure for its job; open another only when the first routes you onward.
- **Everything here is MIT.** Each skill folder ships its own `LICENSE` file.
- **Skills are instructions, not code to run.** Follow destructive-operation
  and secret-handling safeguards in the host environment; never paste secrets
  or private data into external tools.

## Tooling

```bash
python tools/validate_skills.py
python tools/build_catalog_page.py --check
python tools/find_skill.py "accessibility"
python tools/install_skill.py accessibility-audit --dest ~/.agents/skills
```
