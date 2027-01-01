---
name: engineering
description: Route engineering practice work in Skillforge Lite — code review, systematic debugging, Git hygiene, API design review, defensive security review, database migration safety, and dependency upgrades. Load when the task is reviewing, fixing, or safely changing code.
---

# Engineering bundle

Open this bundle when the task is about **reviewing, debugging, or safely
changing code and infrastructure**. Pick one primary skill, then open its
`SKILL.md`.

## Decision table

| Task | Primary skill | Skill file |
| --- | --- | --- |
| Review a pull request or diff with a severity-ranked checklist and a verdict | `code-review-checklist` | `skills/engineering/code-review-checklist/SKILL.md` |
| Debug a bug systematically: reproduce, gather evidence, test hypotheses, fix the root cause, add a regression test | `debugging-playbook` | `skills/engineering/debugging-playbook/SKILL.md` |
| Commit, branch, clean up history, rebase, or recover a messy repository | `git-hygiene` | `skills/engineering/git-hygiene/SKILL.md` |
| Review HTTP or RPC API design for resources, status codes, errors, versioning, auth, and limits | `api-design-review` | `skills/engineering/api-design-review/SKILL.md` |
| Review a change for secrets, auth, injection, SSRF, uploads, sessions, CORS/CSRF, and data exposure | `security-basics-review` | `skills/engineering/security-basics-review/SKILL.md` |
| Plan or review production schema and data migrations with safe rollout and rollback | `db-migration-safety` | `skills/engineering/db-migration-safety/SKILL.md` |
| Upgrade dependencies safely, one major at a time, with tests and a rollback path | `dependency-upgrade` | `skills/engineering/dependency-upgrade/SKILL.md` |

## Order of operations

- **Bug report → fix:** `debugging-playbook` finds the root cause;
  `frontend-testing` (web-quality) or the relevant test suite pins the
  regression; `code-review-checklist` reviews the fix.
- **Schema or API change:** design with `db-migration-safety` or
  `api-design-review`, then review with `code-review-checklist` and
  `security-basics-review` when the change touches auth, data, payments,
  uploads, or external requests.
- **Security-sensitive change:** run `security-basics-review` alongside
  `code-review-checklist`; route vulnerability reports privately rather than
  discussing details publicly.
- **Dependency work:** `dependency-upgrade` first; then run tests and review
  the lockfile diff with `code-review-checklist`.

## Overlap resolution

- `code-review-checklist` vs `security-basics-review`: the checklist is the
  general review; security review goes deeper on auth, input handling, secrets,
  and data exposure. Use both for security-sensitive changes.
- `debugging-playbook` vs `code-review-checklist`: debugging finds the root
  cause; code review evaluates a proposed diff. Do not use a review checklist
  as a substitute for reproduction.
- `db-migration-safety` vs `api-design-review`: migrations own storage changes
  and rollout; API review owns the wire contract. Changes that alter both need
  both.

## License

All seven skills are original, MIT-licensed work; each folder ships its own
`LICENSE` file.
