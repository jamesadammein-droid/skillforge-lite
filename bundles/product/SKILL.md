---
name: product
description: Route product work in Skillforge Lite — writing right-sized specs (one-pagers, PRDs, design briefs) and triaging bug reports, feature requests, and incoming issues. Load when shaping what to build or deciding what to do with a report.
---

# Product bundle

Open this bundle when the work is about **deciding what to build and what to do
next** — turning an idea into a shared, testable plan, or moving an issue queue
to clear decisions. For implementation guidance open
`bundles/engineering/SKILL.md`; for documentation open
`bundles/writing/SKILL.md`.

## Decision table

| Task | Primary skill | Skill file |
| --- | --- | --- |
| Turn a feature idea, request, or project into a right-sized spec with goals, requirements, acceptance criteria, and risks | `spec-writing` | `skills/product/spec-writing/SKILL.md` |
| Triage a bug report, feature request, or issue queue: reproduce, classify, deduplicate, scope, and record a decision | `issue-triage` | `skills/product/issue-triage/SKILL.md` |

## Skill notes

### `skills/product/spec-writing/SKILL.md`

- **Use when:** a feature, project, or platform change needs agreement before
  implementation, or a review keeps reopening scope questions.
- **Right-size it:** one-pager for small changes, PRD for cross-functional
  work, design brief/RFC for architectural trade-offs.
- **Note:** outcomes over outputs — goals have measurable success metrics, and
  requirements map to acceptance criteria. Non-goals are mandatory.

### `skills/product/issue-triage/SKILL.md`

- **Use when:** triaging new issues, cleaning up a backlog, or deciding what to
  do with a single bug report or feature request.
- **Returns:** a per-issue decision, type/severity/priority, labels/owner,
  reproduction or missing information, a public comment, and follow-ups.
- **Safety:** security vulnerabilities and exposed secrets go to a private
  channel; never paste private data or exploit details into public issues.

## Order of operations

- **Incoming request → buildable plan:** `issue-triage` confirms the request is
  real, scopes it, and decides accepted/needs-info/declined. For accepted
  non-trivial features, `spec-writing` produces the plan and acceptance
  criteria. Then engineering skills implement and review.
- **Bug report → fix:** `issue-triage` reproduces, sets severity/priority, and
  writes acceptance criteria; `skills/engineering/debugging-playbook/SKILL.md`
  finds the root cause; tests pin the regression.
- **Ambiguous issue:** ask specific questions in triage rather than writing a
  spec on assumptions.

## Overlap resolution

- `spec-writing` vs `issue-triage`: triage decides what an incoming report is
  and whether to accept it; spec-writing turns an accepted, non-trivial change
  into a plan. A small accepted request may skip the full spec.
- `issue-triage` vs `skills/engineering/security-basics-review/SKILL.md`:
  triage routes a security report privately; security review reviews the code
  fix. Never discuss vulnerability details publicly during triage.

## License

Both skills are original, MIT-licensed work; each folder ships its own
`LICENSE` file.
