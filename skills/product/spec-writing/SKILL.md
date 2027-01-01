---
name: spec-writing
description: Write a right-sized product or feature spec (one-pager, PRD, or technical design brief) — problem and evidence, goals and non-goals, users, requirements, edge cases, acceptance criteria, metrics, rollout, risks, and open questions. Use when turning an idea or request into a shared, testable plan before implementation.
---

# Spec writing

A spec aligns people on **what problem is being solved, for whom, how we'll
know it worked, and what is explicitly out of scope** before code is written.
Write the smallest document that prevents expensive misunderstanding.

## When to use

- Turning a feature request, bug cluster, or idea into a buildable plan.
- Kicking off a project or a multi-day feature.
- A stakeholder disagreement keeps resurfacing because nothing is written down.
- Reviewing a spec or RFC for completeness and testability.

For issue-level bugs and requests, use `skills/product/issue-triage/SKILL.md`.
For API contracts specifically, pair with
`skills/engineering/api-design-review/SKILL.md`. For docs style, use
`skills/writing/technical-writing/SKILL.md`.

## 1. Choose the size

| Size | When | Length |
| --- | --- | --- |
| One-pager | Small feature, clear problem, one team | ~1 page: problem, goal, proposal, acceptance, non-goals |
| PRD | Cross-functional feature, unclear scope, multiple stakeholders | 2–4 pages with requirements, metrics, rollout |
| Design brief / RFC | Architecture or platform change with trade-offs | 1–3 pages: constraints, options, decision, migration, risks |

Do not write a full PRD for a button change. Do not ship a one-liner for a
change that affects data models, billing, or multiple teams.

## 2. Spec structure

### 1. Title and summary

A specific title ("Team billing seats: self-serve seat changes") and a 2–3
sentence summary: who has the problem, what we will do, and the expected
outcome. Include status (draft / in review / approved), author, date, and
reviewers.

### 2. Problem and evidence

- What is happening today and why it matters now? Who is affected and how often?
- Evidence: user research quotes, support tickets, analytics, sales feedback,
  usability findings, incident data. Label assumptions as assumptions.
- What happens if we do nothing?

### 3. Goals, success metrics, and non-goals

- **Goals:** outcomes, not outputs. "Admins can change seat count without
  contacting support" rather than "Add a seats page".
- **Success metrics:** 1–3 measurable signals with baseline and target (e.g.
  "Reduce billing-related support tickets from X/week to Y/week within 30 days").
  Include a guardrail metric if the change could cause harm.
- **Non-goals:** explicitly out of scope for this iteration — this prevents
  scope creep and answers "what about…?" up front.

### 4. Users and scenarios

- Primary and secondary users; what they are trying to accomplish.
- Key scenarios in user terms: trigger → current pain → desired flow.
- Link to designs, flows, or prototypes when they exist; otherwise describe the
  UX at a level that makes edge cases clear (not pixel-level).

### 5. Requirements

Separate must/should/could or use clear priority labels. Each requirement is
observable and testable:

- **Functional:** what the system must do, including inputs, permissions,
  states (empty/loading/error/success), limits, and defaults.
- **Non-functional:** performance, accessibility (WCAG 2.2 AA baseline),
  reliability, privacy, security, localization, compatibility, observability.
- **Constraints:** deadlines, dependencies, platform limits, compliance, budget.

### 6. Edge cases and failure modes

List the cases people forget: zero/one/many items, missing permissions, expired
sessions, duplicate actions, concurrent edits, offline/slow networks, partial
failures, accidental deletion, data migration, billing proration, localization.
For each: expected behavior or a link to the decision.

### 7. Acceptance criteria

Write criteria that a QA engineer or test can check, in Given/When/Then or a
checklist. Cover the primary path, important edge cases, permissions, error
handling, and accessibility basics. Every must-have requirement should map to
at least one criterion.

Example:

```text
Given an org admin on the billing page
When they change seats from 5 to 8 and confirm
Then the subscription updates, the invoice preview shows the prorated amount,
     a confirmation is announced to assistive tech, and a success message appears.
```

### 8. Rollout, measurement, and risks

- **Rollout:** feature flag, staged rollout percentage, internal dogfood, beta
  customers, launch communication, documentation needs.
- **Measurement plan:** events/properties to instrument, dashboards, who
  reviews results and when.
- **Risks and mitigations:** technical, product, security/privacy, legal,
  migration, support load. Include a rollback plan for risky changes.
- **Dependencies and owners:** teams/teams' prerequisites, decisions needed from
  whom, by when.

### 9. Alternatives considered

Briefly note meaningful alternatives (including "do nothing") and why this
approach wins. One paragraph each is enough; skip for trivial features.

### 10. Open questions

A numbered list with an owner and needed-by date for each unresolved decision.
Resolve them before approval or mark them as explicit follow-ups.

## 3. Review checklist

- [ ] The problem is stated with evidence and the affected user is named.
- [ ] Goals are outcomes, with measurable success metrics and non-goals.
- [ ] Requirements are prioritized and testable; no hidden must-haves in the
      prose.
- [ ] Edge cases, permissions, and failure states are covered.
- [ ] Acceptance criteria cover the main path, edge cases, and accessibility.
- [ ] Rollout, instrumentation, risks, and rollback are addressed.
- [ ] Open questions have owners and deadlines.
- [ ] A reader outside the project can understand it without a meeting.

## 4. Keep it alive

- Version or date the spec; link decisions made in review and update the doc as
  scope changes.
- Link the spec from the issue/PR tracker; reference requirement IDs in commits
  and tickets when traceability matters.
- If the scope changes materially after approval, update the spec and re-check
  goals, metrics, and acceptance criteria.

## Output format

Return the spec in Markdown using the sections above (drop sections that do not
apply for a one-pager). End with an "Open questions" list and a short note on
what needs approval.

## Avoid

- Solution-first specs that skip the problem and evidence.
- Requirements like "make it fast" or "good UX" with no observable meaning.
- Vague success ("users will be happier") without a measurable signal.
- Omitting non-goals, edge cases, or rollout/rollback, which causes surprises
  later.
- A 10-page document for a small, reversible change.

## Done when

- The spec names the problem, users, goals, non-goals, requirements, and
  acceptance criteria clearly enough to build and test from.
- Edge cases, rollout, measurement, risks, and open questions are addressed.
- Reviewers can approve or raise specific objections without needing a meeting.
