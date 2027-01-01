---
name: debugging-playbook
description: Debug a bug systematically instead of guessing — reproduce it, collect evidence, narrow the scope with bisection or instrumentation, form and test one hypothesis at a time, fix the root cause, add a regression test, and write a short incident note. Use for failing tests, crashes, flaky behavior, performance regressions, and production issues.
---

# Debugging playbook

Debugging is a search problem. Keep a written log of what you observed, what
you changed, and what happened. Never apply multiple speculative fixes at once;
you will not know which one mattered.

## When to use

- A test fails, a build breaks, or behavior disagrees with the spec.
- A bug is flaky, environment-specific, or only happens in production.
- A performance or resource regression needs a cause.
- You are about to say "that's weird" or "let me just try…".

Safety boundary: if the issue is in production or affects user data, prefer
read-only inspection and approved runbooks. Do not run destructive commands,
"quick fixes" on live data, or debug by weakening security controls (TLS
verification, auth checks, sandboxing). Ask for help before any risky action.

## The loop

### 1. State the symptom precisely

Write one or two sentences:

- **Expected:** what should happen.
- **Actual:** what happens instead, with exact error text/status/values.
- **Scope:** who/what/when/where — environment, version, OS/browser, user,
  input, frequency, first known occurrence.
- **Impact:** what it blocks or corrupts; is there a workaround?

Vague reports ("login is broken") get turned into specific reproductions
first.

### 2. Reproduce reliably

Find the smallest command, request, test, or interaction that shows the bug.

- Capture exact inputs, seed data, environment variables (redact secrets), and
  versions.
- If it only reproduces sometimes, record the failure rate and conditions
  (time, concurrency, order, network, data volume).
- Check recent changes in the affected area (`git log`, `git bisect`, dependency
  or config diffs, deploy history).
- If you cannot reproduce yet, do not guess a fix: improve observability,
  obtain logs/traces, or ask for missing reproduction details.

### 3. Collect evidence before changing code

Gather the facts that distinguish hypotheses:

- Full error message and stack trace (with symbolication/source maps where
  needed); check the log lines before and after the failure.
- Inputs and outputs at the boundary of the failing operation.
- Relevant state: feature flags, config, environment, data records, cache
  contents, versions.
- For performance: a profile/trace and baseline timings, not impressions.
- For flaky tests: run repeatedly and in isolation vs with the full suite, note
  ordering and shared state.

Redact secrets and personal data from anything you paste into issues or chat.

### 4. Narrow the search space

Useful techniques, cheapest first:

- **Binary search / `git bisect`** across commits or versions to find the first
  bad change.
- **Divide the pipeline:** confirm each stage's output (request received?
  parsed? authorized? query returned? rendered?). Find the first stage where
  reality diverges from expectation.
- **Minimize:** remove unrelated config, data, middleware, or code until the
  bug still reproduces in the smallest case.
- **Compare with a working case:** diff inputs, environment, and code path.
- **Read the actual implementation and docs** of the failing library/API —
  including version-specific behavior; do not rely on memory.
- **Instrument:** add temporary logging/breakpoints/metrics around the suspected
  boundary. Make diagnostics structured and easy to remove.

### 5. Form one hypothesis at a time

Write it as a falsifiable statement: "The request times out because the cache
client is initialized before env vars load." Then:

1. Predict what you should see if it is true.
2. Run the smallest test/observation that can falsify it.
3. Record the result. If false, discard the hypothesis — do not bend evidence
   to fit it.

If three hypotheses fail, return to evidence collection and widen the scope
instead of guessing faster.

### 6. Fix the root cause

Once the cause is confirmed:

- Make the smallest correct change that fixes the cause, not the symptom.
- Check all callers and sibling code paths for the same defect.
- Remove temporary instrumentation.
- Verify the original reproduction now succeeds and adjacent behavior is
  unchanged.
- If the fix is risky or urgent, consider a feature flag or staged rollout; do
  not skip verification.

### 7. Prove it stays fixed

- Add a regression test that fails before the fix and passes after it. If a
  test is impractical (production-only, UI, infra), document the manual
  verification and add monitoring/alerting for the failure mode.
- Run the affected test suite (and the full suite when quick).
- Confirm no new warnings, errors, or performance regressions.

### 8. Write it down

A short note (PR description, issue comment, or incident doc):

- Symptom and impact.
- Root cause with the evidence that proved it.
- Fix and why it is correct.
- How it was verified.
- Follow-ups to prevent recurrence (test, guard, alert, docs).

## Special cases

### Flaky tests

Reproduce with repeated runs (`--count`/loop), isolate from the full suite,
then inspect for time/order/shared state/network/randomness/unawaited async.
Fix the underlying nondeterminism; do not mask it with sleeps or blind retries.

### Production issues

Stabilize first (rollback, feature flag off, drain) according to the project's
runbook, then debug with read-only tools. Keep a timeline with timestamps in
UTC. Avoid changing multiple variables at once; preserve evidence (logs,
traces, snapshots) before cleanup.

### "Works on my machine"

Compare versions, lockfiles, OS/arch, env vars, file paths, line endings,
locale/timezone, permissions, and local state. Reproduce in the same container
or CI environment before changing app code.

## Anti-patterns

- Changing code speculatively and keeping whatever makes the symptom vanish.
- Fixing the symptom (swallowing an error, retrying forever, adding a null
  check without understanding why null appeared).
- Debugging with secrets printed or committed.
- Declaring victory after one passing run without the regression test or a
  repeated flake check.
- Ignoring error logs that "were always there".

## Done when

- The bug is reproduced, the root cause is confirmed with evidence, and the
  fix addresses it.
- The original reproduction passes; a regression test (or documented
  verification + monitoring) is in place.
- Temporary diagnostics are removed and secrets are not exposed.
- A concise explanation and follow-ups are recorded.
