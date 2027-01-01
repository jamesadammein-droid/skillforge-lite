---
name: issue-triage
description: Triage bug reports, feature requests, and incoming issues — reproduce and gather evidence, separate severity from priority, classify and deduplicate, split oversized reports, write clear acceptance criteria, route security or sensitive reports privately, and leave a concise decision record. Use when processing an issue tracker queue or deciding what to do with a report next.
---

# Issue triage

Triage turns raw reports into decisions: **is it real, how bad is it, how soon
do we act, who owns it, and what does "done" mean?** Be consistent, kind, and
transparent in writing.

## When to use

- Working through a backlog of new or unlabeled issues.
- A bug report needs reproduction, severity/priority, and an owner.
- A feature request needs scoping or a clear yes/no/later decision.
- Duplicates, stale issues, or vague reports need cleanup.

For writing the larger plan behind a feature, use
`skills/product/spec-writing/SKILL.md`. For reproducing and fixing a bug, pair
with `skills/engineering/debugging-playbook/SKILL.md`. For security issues, see
the private-routing rule below.

## 1. Safety and privacy first

- **Security reports** (vulnerabilities, exposed secrets, auth bypass, injection,
  data exposure): do not discuss details in public issues or comments. Move the
  report to the project's private security channel (private advisory, security
  email, or maintainers privately) and leave a public comment only saying it was
  received and routed privately. Do not paste tokens, personal data, or
  exploit details into public tickets.
- **Personal data:** redact emails, phone numbers, addresses, account IDs,
  access tokens, and screenshots containing them. Ask for a minimal redacted
  reproduction instead.
- Never encourage testing against systems the reporter does not own.

## 2. Read and classify

Identify the issue type and fill gaps before labeling:

| Type | Use for | Triage goal |
| --- | --- | --- |
| Bug | Something that worked or should work is broken | Reproduce, severity, component, accepted or needs info |
| Feature request | New capability or behavior change | Problem validation, scope, priority, decision |
| Question / support | Usage help, docs confusion | Answer or point to docs; close or convert to docs issue |
| Task / chore | Internal work: refactor, deps, infra, docs | Scope and priority |
| Duplicate / invalid | Already tracked, spam, not actionable | Link, close with a brief reason and next step |

Check first: is it already reported? Search open and closed issues by symptom,
error text, and component. If duplicate, link the canonical issue and add any
new reproduction details there — don't just close silently.

## 3. Reproduce bugs

Before deciding severity:

1. Follow the reporter's exact steps on the stated version/environment, then on
   the current default branch/release.
2. Capture: steps to reproduce, expected vs actual, version/commit, OS/browser/
   runtime, logs/error text, screenshots if useful, frequency (always/
   sometimes), and a minimal reproduction (repo, snippet, or saved input).
3. Try to narrow it: does it happen on a fresh account/clean config? With a
   specific data shape? After a specific release?
4. If it cannot be reproduced or the report lacks details, ask **specific,
   minimal** follow-up questions (a short numbered list) and label
   `needs-info` with a response deadline. If the reporter replies, re-triage;
   if not, apply the stale policy.

If the bug is confirmed, record the reproduction in the issue (or a linked
comment) so the fixer doesn't repeat the investigation.

## 4. Severity vs priority

They are different axes: **severity** is impact if it happens; **priority** is
when we should fix it relative to everything else.

Severity:

- **S1 — Critical:** data loss/corruption, security breach, outage, no
  workaround for a core flow, affects most/all users.
- **S2 — High:** major feature broken or seriously degraded for a significant
  group; workaround exists but is painful.
- **S3 — Medium:** minor feature bug, cosmetic issue with real usability impact,
  limited scope.
- **S4 — Low:** cosmetic nit, rare edge case, nice-to-have polish.

Priority (P0–P3) is set with the team's goals and roadmap:

- **P0:** drop everything — active incident or imminent risk.
- **P1:** next up, current cycle; high impact or committed deadline.
- **P2:** scheduled/backlog with a target; matters but not urgent.
- **P3:** later / watchlist / won't do for now (explain why if closing).

Use a matrix: S1 is usually P0/P1; S2 is P1/P2; S3 is P2/P3; S4 is P3. Override
only with a written reason (e.g. a visible cosmetic bug on a launch page may be
P1 despite S4).

## 5. Triage feature requests

- Find the underlying problem or job, not just the proposed solution: "What are
  you trying to accomplish? What do you do today?" Ask if missing.
- Check whether it fits the product direction and existing scope; look for a
  simpler existing workaround or related request.
- Estimate rough value vs cost/risk; note dependencies.
- Decide and respond with one of: **accepted** (with scope/acceptance criteria),
  **needs more evidence** (what evidence would change the decision),
  **deferred** (why and what would trigger revisiting), or **declined** (with a
  respectful reason and alternatives).
- Keep decisions consistent: check for a related prior decision or policy.

## 6. Labels, ownership, and milestones

Apply the project's existing taxonomy consistently — typically:

- type (`bug`, `feature`, `docs`, `question`, `security` when appropriate),
- area/component (`area:auth`, `area:ui`, `area:api`),
- status (`needs-triage`, `needs-info`, `accepted`, `blocked`, `in-progress`,
  `stale`),
- priority/severity (`P1`, `S2` or a documented equivalent),
- size/estimate when the team uses them.

Add an owner/assignee or a team label when accepted. Don't invent labels that
break existing automation; if the taxonomy is missing a category, propose it.

## 7. Write acceptance criteria and split

- For accepted issues, add concrete acceptance criteria (checklist or
  Given/When/Then) covering the primary behavior, edge cases, permissions, and
  accessibility basics.
- If an issue mixes several problems or a large feature with bugs, split it into
  focused issues linked to the original. Each split should be independently
  actionable.
- Link related issues (blocks/blocked by, duplicate, follow-up) so context is
  not lost.

## 8. Decision record comment

Leave a concise comment that closes the loop (use the project's tone; be kind
and specific):

```text
Thanks for the report — reproduced on <version/commit>.
- Steps: <minimal steps>
- Expected / actual: …
- Severity/priority: S2 / P1
- Decision: accepted for <milestone/cycle>; owner <name/team>.
- Acceptance criteria: … (or link)
- Next step for reporter: … (if anything)
```

For needs-info: list exact questions and the deadline. For duplicates: link the
canonical issue. For declined/deferred: explain the trade-off and what would
change the decision. Close only with a clear resolution reason.

## 9. Keep the queue healthy

- Run a regular review for `needs-info` (close after the stated window if no
  reply, with an invitation to reopen), untriaged aging items, and accepted
  items missing an owner.
- Periodically revisit P3/deferred items and stale decisions when priorities
  change.
- Track triage metrics if useful (time to first response, time to triage,
  percentage of issues with reproduction/acceptance criteria), not vanity
  counts.

## Output format

For each issue triaged, produce:

1. **Decision** — accepted / needs-info / duplicate / deferred / declined.
2. **Type, severity, priority** — with a one-line justification.
3. **Labels, owner, milestone** — as applicable.
4. **Evidence** — reproduction or missing details.
5. **Comment** — the public reply to post (redacted, respectful).
6. **Follow-ups** — split issues, links, or review date.

## Avoid

- Confusing severity with priority; marking everything urgent.
- Closing bugs as "cannot reproduce" without a real attempt or specific
  follow-up questions.
- Debating feature requests in public without recording the final decision.
- Pasting private data or security details into public issues.
- Accepting vague requests without acceptance criteria, then discovering scope
  during implementation.
- Leaving `needs-info` issues open forever with no deadline or cleanup.

## Done when

- Every processed issue has a type, severity/priority (for bugs), labels, and a
  clear decision.
- Bugs that can be reproduced include reproduction steps; missing details have
  specific follow-up questions and a deadline.
- Accepted items have acceptance criteria and an owner or next step.
- The reporter has a public comment explaining what happens next.
