---
name: frontend-testing
description: Choose and write a pragmatic frontend test strategy — what to cover with unit, component, integration, and end-to-end tests, how to query the UI like a user, mock the network without mocking the behavior, avoid snapshots and implementation-detail tests, and keep CI fast and deterministic. Use when adding tests to a web app or reviewing a fragile frontend suite.
---

# Frontend testing

Test behavior users can observe, at the lowest level that gives confidence, and
keep the suite fast enough that people actually run it. The goal is not maximum
coverage; it is confidence to change code.

## When to use

- Adding tests to a new or untested frontend area.
- A suite is slow, flaky, or breaks on every refactor.
- Deciding whether a change needs a unit, component, integration, or E2E test.
- Setting up CI test commands and quality gates.

For accessibility-specific checks, pair with
`skills/web-quality/accessibility-audit/SKILL.md`. For fixing failures found by
tests, use `skills/engineering/debugging-playbook/SKILL.md`.

## 1. Classify what you are testing

Prefer the lowest level that still exercises the real user-visible behavior:

| Level | Good for | Avoid when |
| --- | --- | --- |
| Static checks (types, lint) | Syntax, types, import mistakes, many refactors | They cannot prove behavior |
| Unit | Pure functions: formatters, validators, reducers, calculations | The logic is mostly DOM/browser behavior |
| Component | One component's rendered states and interactions in isolation | It requires mocking half the app |
| Integration | A flow inside the real app shell: routing, data layer, state, forms | A smaller component test already covers it |
| End-to-end (E2E) | Critical user journeys across real browser + server: sign-in, checkout, publish | Exhaustive field validation or styling details |

A healthy UI app typically leans on component + integration tests, with a thin
set of E2E tests on the handful of revenue- or trust-critical paths. Do not
chase a coverage number at the expense of meaningful assertions.

## 2. Write tests through the user's eyes

Use the Testing Library family or equivalent accessible queries:

- **Query by role, label, and text** (`getByRole('button', { name: 'Save' })`,
  `getByLabelText('Email')`) before `data-testid`.
- Use `data-testid` only when no accessible query is stable and meaningful.
- Never query by CSS class, tag structure, or component internals unless there
  is no alternative; those tests punish refactors.
- Interact as a user would: click, type, tab, select. Use `userEvent`-style APIs
  rather than firing raw events where possible.
- Assert on visible output and accessible state: rendered text, roles,
  `aria-*` state, URL, network calls that matter — not internal state variables
  or child component names.

## 3. Component test pattern

For each meaningful component state, cover:

- default render with realistic props/data;
- loading, empty, and error states that users will see;
- primary interaction (open/close, submit, select, toggle, keyboard escape);
- validation and disabled states where relevant;
- one test per bug fix to pin the regression.

Keep fixtures small and realistic. Use factories/builders for test data so each
test states only what matters.

## 4. Network and data mocking

- Prefer mocking at the network boundary (MSW or equivalent) so components use
  their real data-fetching and state code.
- Mock with realistic payloads, including error and slow responses; assert the
  UI handles them.
- Do not mock the module that contains the logic you are trying to test.
- If a test needs many mocks, that is a signal to move the test up to an
  integration level or refactor the component boundary.
- Reset mock handlers between tests; avoid shared mutable state.

## 5. End-to-end tests

Keep E2E for critical journeys only, and make them dull:

- Use role/label selectors, not brittle XPath or CSS chains.
- Create test data through APIs or fixtures, not by clicking through setup
  screens for every test.
- Run against a production-like build, not the dev server, when feasible.
- Mock or sandbox third-party services; never let tests charge cards, send
  email, or depend on live data.
- Wait on observable UI state or network responses, never fixed sleeps.
- Capture trace/screenshot/video on failure; run them in CI on a fixed browser
  version.

## 6. Flake control

- Run new or suspicious tests repeatedly (for example 20–50 times) to expose
  nondeterminism before merging.
- Remove sources of time/order dependence: fake timers for debounce/throttle,
  stable dates/timezones/locales, unique data per worker.
- Isolate tests: no ordering dependencies, no shared users/records across
  parallel workers.
- Do not "fix" flakes with arbitrary `sleep` or global retries; find the race
  and wait on the right condition. Retries can hide real bugs — if used at all,
  log and investigate every retry.
- Quarantine a flaky test only with an owner and a fix-by date.

## 7. CI and workflow

- Keep the default test command fast (often under a few minutes); split slower
  E2E into a separate job or run on relevant paths.
- Run tests on the same Node/browser versions used in production; pin versions
  in CI.
- Fail the build on test failures; treat skipped tests without a reason as
  errors in review.
- For visual regressions, use screenshot tests only on stable components/pages
  with deterministic data and fonts; review diffs intentionally.
- Coverage is a guide for finding untested branches, not a gate to game.

## Review checklist for a frontend test PR

- [ ] Each test name describes a user-visible behavior, not an implementation.
- [ ] Queries use roles/labels/text; no class-name or deep DOM coupling.
- [ ] Loading, empty, and error states are covered where relevant.
- [ ] Network failures are represented; no unmocked live calls in tests.
- [ ] No arbitrary sleeps; waits target an observable condition.
- [ ] Fixtures are minimal and deterministic (fixed time/randomness).
- [ ] A bug fix includes a regression test that failed before the fix.
- [ ] Test runtime is reasonable; slow E2E is justified by user impact.

## Output format

When adding or reviewing tests, report:

1. **Strategy** — which levels you used for which risks and why.
2. **Tests added/changed** — file paths and behaviors covered.
3. **Gaps** — important untested behavior and the recommended level for it.
4. **Run results** — command used, pass/fail, duration, and known flakes.

## Avoid

- Testing implementation details (internal state, private methods, CSS classes).
- Snapshot-everything tests that pass through any change and get blindly
  updated.
- Mocking away the exact behavior under test.
- Endless E2E suites that duplicate cheaper component coverage.
- Chasing 100% coverage with assertion-free tests.
- Retrying flakes forever instead of fixing the cause.

## Done when

- The chosen test levels match user risk and run fast enough for CI.
- New behavior and each bug fix are pinned by observable tests.
- Tests are deterministic and free of arbitrary sleeps and live third parties.
