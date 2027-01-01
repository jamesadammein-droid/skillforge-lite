---
name: code-review-checklist
description: Review a pull request or diff with a structured, severity-ranked checklist — correctness, edge cases, security, performance, tests, API compatibility, readability, and docs — and return actionable comments with file/line references plus a clear approve, request-changes, or comment verdict. Use when reviewing code or preparing one for review.
---

# Code review checklist

A good review catches defects that matter, explains why they matter, and stays
respectful of the author's time. Review the change against its stated intent,
not against how you would have written it.

## When to use

- Reviewing a pull request, patch, or local diff.
- Self-reviewing your own changes before requesting review.
- Setting review expectations for a team or repository.

For a deeper security pass use `skills/engineering/security-basics-review/SKILL.md`;
for schema changes use `skills/engineering/db-migration-safety/SKILL.md`; for
API surface changes use `skills/engineering/api-design-review/SKILL.md`. This
skill is the general gate and can point to those when needed.

## 1. Understand before commenting

1. Read the PR title/description and linked issue or spec. If the intent is
   unclear, ask for it before guessing.
2. Check scope: does the diff do one coherent thing? Flag unrelated refactors,
   drive-by formatting, or hidden behavior changes.
3. Skim the diff to map the change, then read each changed file in context of
   its callers and tests.
4. Run or check CI results. If tests or lint fail, note that before line-level
   nits.
5. For anything non-trivial, check out the branch and exercise the behavior
   locally if you can.

## 2. Review dimensions

### Correctness and edge cases

- Does the code do what the description and tests say, for normal and boundary
  inputs (empty, zero, null/undefined, max size, duplicate, concurrent)?
- Are error paths handled: failures, timeouts, retries, partial success,
  cleanup, and rollback?
- Are off-by-one, ordering, timezone/date, encoding, locale, and floating-point
  issues avoided?
- Do state changes stay consistent (no half-updated caches, stores, or UI)?
- Is anything unintentionally removed or made unreachable?

### Security and privacy

- Any secrets, tokens, credentials, or PII in code, logs, fixtures, or
  screenshots?
- Is external input validated and encoded for its sink (SQL/NoSQL, shell, HTML,
  URLs, file paths, headers)?
- Are authorization checks present on every new route/handler/query, not just
  authentication?
- Any dangerous defaults (permissive CORS, open redirects, disabled TLS checks,
  unsafe deserialization, path traversal)?
- If the change touches auth, payments, file upload, or user data, run a deeper
  pass with `skills/engineering/security-basics-review/SKILL.md`.

### Tests

- Are new behaviors covered by tests that would fail without the change?
- Do tests cover edge/error cases, not just the happy path?
- Are tests deterministic and isolated (no sleeps, live services, shared state)?
- Does the test actually assert the behavior, or only that code runs?
- Is a bug fix accompanied by a regression test?

### Performance and resource use

- Any accidental O(n²) loops, N+1 queries, repeated expensive calls, or work on
  every render/request that could be cached or deferred?
- Unbounded memory/queue growth, missing pagination or limits, leaks from
  listeners/timers/subscriptions?
- Frontend bundle impact of new dependencies; large assets or eager imports.
- For user-visible pages, check budget impact with
  `skills/web-quality/web-performance-budget/SKILL.md` when relevant.

### API and compatibility

- Are public interfaces, CLI flags, config keys, events, or database schemas
  changed? Is the change backward compatible, or is a migration/versioning plan
  included?
- Error semantics and return shapes consistent with existing code?
- Deprecations documented and announced.

### Readability and maintainability

- Names describe intent; comments explain why, not what; dead code and
  commented-out blocks removed.
- Functions and files stay reasonably sized; duplicated logic is extracted only
  when the shared abstraction is real.
- Match the codebase's conventions; avoid personal style churn.
- No debug logging, TODOs without tracking, or temporary hacks left behind.

### Docs and operations

- README/help text/API docs updated when behavior or configuration changes.
- Changelog entry added if the project tracks changes.
- Logging/metrics/alerts adequate for new failure modes; runbooks updated when
  operational steps change.
- Feature flags or rollout steps present for risky changes.

## 3. Classify comments

Use a consistent severity prefix so authors know what blocks merge:

- **Blocking** — bug, security issue, data loss risk, broken compatibility, or
  missing tests for a core behavior. Must be resolved before merge.
- **Should** — meaningful improvement or likely future bug; address now or
  record a follow-up with a reason.
- **Nit** — local style or preference; never blocks merge. Mark optional.
- **Question** — you need understanding before deciding; ask without implying a
  defect.

Comment guidance:

- Point to file and line (or a small snippet) and explain the impact.
- Suggest a concrete alternative or ask a question that leads to one.
- Praise good simplifications or thorough tests when you see them — briefly.
- Do not rewrite the author's code as a demand unless asked; attach a patch or
  snippet for clarity when helpful.
- Avoid bikeshedding and repeated comments on the same pattern; mention once and
  say "same elsewhere".

## 4. Verdict

End with one clear outcome:

- **Approve** — no blocking issues; optional nits may remain.
- **Request changes** — one or more blocking issues, each listed clearly.
- **Comment** — questions or non-blocking concerns need discussion first.

Summarize in 2–5 lines: what was reviewed, what blocks merge, and what you
verified (tests run, manual checks). Do not approve a diff you have not read
enough to explain.

## PR author self-review (before requesting review)

- [ ] The diff is small enough to review and limited to the stated change.
- [ ] Tests pass locally and new tests fail without the fix.
- [ ] No secrets, debug code, or unrelated formatting changes.
- [ ] Docs, changelog, and migration notes included when needed.
- [ ] The description says what changed, why, and how it was verified.

## Output format

```text
Verdict: Approve | Request changes | Comment
Summary: <2–3 lines: scope reviewed, main finding, what you verified>

Blocking
- path/to/file:42 — <issue, impact, suggested fix>

Should
- path/to/file:88 — <suggestion>

Nits / questions
- path/to/file:12 — <optional note>

What I verified: <tests run, manual checks, or what I could not run>
```
