# Skillforge Lite

[![CI](https://github.com/jamesadammein-droid/skillforge-lite/actions/workflows/ci.yml/badge.svg)](https://github.com/jamesadammein-droid/skillforge-lite/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**A small, public, MIT-only collection of 16 agent skills in four categories —
built as a distilled edition of Skillforge so any AI agent can load only the
one skill it needs.**

Every file in this repository is MIT-licensed original work. There are no
third-party skills here.

```
router  →  category bundle  →  one skill's SKILL.md
```

- [`router/SKILL.md`](router/SKILL.md) — the only file an agent reads first.
  It maps tasks to one of four bundles.
- **Four category bundles** — compact decision tables that pick the right skill
  and explain overlaps.
- **16 original skills** — each with a `SKILL.md` and its own MIT `LICENSE`.
- **`catalog.json`** — machine-readable source of truth for the repository.
- **Tooling** — a zero-dependency validator, tests, a generated catalog page,
  a search command, and a safe install helper.

## Quick start

```bash
python tools/validate_skills.py            # 0 errors, 0 warnings
python -m unittest discover -s tests -t .  # test suite
python tools/build_catalog_page.py --check # generated page is current
python tools/find_skill.py "accessibility"
python tools/install_skill.py accessibility-audit --dest ~/.agents/skills
```

Requires Python 3.10 or newer; no third-party packages are needed.

## Skills

### Web quality — [`bundles/web-quality/SKILL.md`](bundles/web-quality/SKILL.md)

| Skill | What it does |
| --- | --- |
| [`accessibility-audit`](skills/web-quality/accessibility-audit/SKILL.md) | Audit a page, component, or flow against WCAG 2.2 AA and return prioritized, file-referenced findings. |
| [`web-performance-budget`](skills/web-quality/web-performance-budget/SKILL.md) | Set measurable Core Web Vitals budgets and make a page meet them. |
| [`seo-metadata`](skills/web-quality/seo-metadata/SKILL.md) | Write and audit titles, descriptions, canonical URLs, robots directives, social cards, JSON-LD, and sitemaps. |
| [`frontend-testing`](skills/web-quality/frontend-testing/SKILL.md) | Choose and write a pragmatic frontend test strategy across unit, component, integration, and end-to-end tests. |

### Engineering — [`bundles/engineering/SKILL.md`](bundles/engineering/SKILL.md)

| Skill | What it does |
| --- | --- |
| [`code-review-checklist`](skills/engineering/code-review-checklist/SKILL.md) | Review a pull request or diff with a severity-ranked checklist and a clear verdict. |
| [`debugging-playbook`](skills/engineering/debugging-playbook/SKILL.md) | Debug systematically: reproduce, gather evidence, test hypotheses, fix the root cause, add a regression test. |
| [`git-hygiene`](skills/engineering/git-hygiene/SKILL.md) | Keep history clean and safe: atomic commits, focused branches, clean rebases, recovery. |
| [`api-design-review`](skills/engineering/api-design-review/SKILL.md) | Review HTTP or RPC API design for resources, status codes, idempotency, errors, versioning, auth, and limits. |
| [`security-basics-review`](skills/engineering/security-basics-review/SKILL.md) | Defensive code-level security review: secrets, auth, injection, SSRF, uploads, sessions, CORS/CSRF, data exposure. |
| [`db-migration-safety`](skills/engineering/db-migration-safety/SKILL.md) | Plan and review safe production schema and data migrations with rollout and rollback plans. |
| [`dependency-upgrade`](skills/engineering/dependency-upgrade/SKILL.md) | Upgrade dependencies safely, one major at a time, with tests and an easy rollback path. |

### Writing — [`bundles/writing/SKILL.md`](bundles/writing/SKILL.md)

| Skill | What it does |
| --- | --- |
| [`technical-writing`](skills/writing/technical-writing/SKILL.md) | Write tutorials, how-to guides, reference pages, explanations, runbooks, and release notes. |
| [`readme-craft`](skills/writing/readme-craft/SKILL.md) | Write or rewrite a README that takes someone from zero to a working first result. |
| [`ux-microcopy`](skills/writing/ux-microcopy/SKILL.md) | Write clear buttons, labels, navigation, empty states, errors, confirmations, and form hints. |

### Product — [`bundles/product/SKILL.md`](bundles/product/SKILL.md)

| Skill | What it does |
| --- | --- |
| [`spec-writing`](skills/product/spec-writing/SKILL.md) | Write a right-sized spec: problem, goals and non-goals, requirements, acceptance criteria, metrics, risks. |
| [`issue-triage`](skills/product/issue-triage/SKILL.md) | Triage bug reports and feature requests: reproduce, classify, set priority, and record a decision. |

The generated browsable catalog is at [`docs/catalog.html`](docs/catalog.html).

## Repository layout

```
router/SKILL.md          entry point
bundles/<category>/      four category routers
skills/<category>/<name>/  one skill per folder (SKILL.md + LICENSE)
catalog.json             source of truth (16 skills, 4 categories)
tools/                   validator, catalog page builder, search, install
tests/                   unit tests for the tooling
docs/catalog.html        generated static catalog page
```

## License and provenance

Everything here is original work by `jamesadammein-droid`, released under the
[MIT License](LICENSE). Each skill folder also ships its own MIT `LICENSE` file,
and `catalog.json` records `source: "original"` and `license_status: "verified"`
for every skill.

## Adding a skill

1. Create `skills/<category>/<name>/SKILL.md` with YAML frontmatter (`name`,
   `description`) and add a matching `LICENSE`.
2. Register the skill in `catalog.json` under the right category.
3. Mention it in the category bundle and in this README.
4. Run the validator, tests, and `python tools/build_catalog_page.py` to refresh
   `docs/catalog.html`.
