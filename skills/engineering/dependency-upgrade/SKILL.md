---
name: dependency-upgrade
description: Upgrade project dependencies safely — read release notes and breaking changes, update one major at a time, regenerate lockfiles, run tests and builds, apply codemods, resolve peer and transitive conflicts, watch for supply-chain red flags, and keep an easy rollback path. Use when bumping packages, responding to security advisories, or clearing deprecated dependencies.
---

# Dependency upgrade

Upgrades fail when they are done blind in one giant bump. Move deliberately: read
what changed, upgrade in small steps, and let tests and the build prove each
step. Treat the lockfile as part of the product, and treat unfamiliar package
publishes with caution.

## When to use

- Upgrading a library, framework, runtime, or toolchain version.
- Responding to a security advisory or deprecation warning.
- Clearing unused or conflicting dependencies.
- Setting up a repeatable upgrade policy (automation, locks, CI checks).

Safety boundary: never run unvetted install scripts or paste remote installers
piped into a shell. Verify package names against the official registry and
repository before installing. Do not upgrade production-critical systems without
a rollback plan.

## 1. Before upgrading

1. **Inventory the change.** Capture the current version, the target version,
   the dependency type (runtime/dev/peer/transitive), lockfile state, and why
   you are upgrading (feature, security fix, EOL, cleanup).
2. **Read the source of truth.** Read the changelog/release notes and migration
   guide from the current version through the target, including every major
   version in between. List breaking changes, removed APIs, changed defaults,
   new minimum runtime versions, and required peer dependencies.
3. **Check advisories.** Review security advisories for both current and target
   versions (registry audit, advisory database, release notes). Know whether the
   target actually fixes the issue and whether a patch/minor is simpler.
4. **Confirm legitimacy.** For new or unfamiliar packages, check the official
   repo, maintainers, publish history, and install scripts. Be wary of
   typosquats, sudden maintainer changes, or unexplained postinstall scripts.
   Do not run `curl | sh`-style installers.
5. **Check the baseline.** Make sure tests and build pass before you change
   anything; record the baseline so failures can be attributed correctly.

## 2. Upgrade in the right order

- **One ecosystem/package family at a time.** Upgrade a major version on its own
  branch/commit; do not mix a router major with a test-runner major.
- **Runtime first, then framework, then tooling.** For example Node/Python
  runtime → core framework → language/tooling → test/lint/format → utility
  libraries. Respect peer dependency ranges.
- **Direct before transitive.** Upgrade direct dependencies explicitly; remove
  overrides/pins only when the underlying conflict is resolved.
- **Lockfile:** update with the package manager's own command (`npm install`,
  `pnpm up`, `pip-compile`, `poetry lock`, `cargo update -p`, etc.) and commit
  the lockfile diff. Never hand-edit lockfiles or delete them to "fix" a
  conflict without regenerating and reviewing.
- **Automated updates:** use Dependabot/Renovate (or equivalent) for patches and
  minors with CI gates. Handle majors manually with a migration plan.

## 3. Make the code work

- Enable the deprecation warnings from the previous version where possible
  before upgrading; they tell you exactly what to change.
- Apply official codemods when available, then inspect the diff; codemods miss
  edge cases and runtime behavior changes.
- Search the codebase for removed APIs, renamed imports, changed config keys,
  and type/runtime assumption changes (not just compile errors).
- Update config files, build tool settings, CI runtime matrix, and type
  definitions to match the new version.
- Resolve peer warnings explicitly (upgrade the peer, or use an override with a
  comment explaining why and when it can be removed).
- Remove dead packages and old compatibility shims while you are there if they
  are part of the same logical change.

## 4. Verify

- Install from a clean environment (fresh cache/lockfile install) to catch
  lockfile drift.
- Run the full test suite, type checks, lint, and production build.
- Run the app or a smoke test on the primary flows, especially around changed
  libraries (routing, auth, rendering, serialization).
- Pay attention to warnings introduced by the new version; fix or document
  them rather than ignoring.
- For security upgrades, confirm the advisory is actually resolved (audit tool
  output/lockfile version) and check for required configuration changes.
- Measure bundle size or performance if the dependency affects frontend or
  hot paths.

## 5. Rollback and documentation

- Keep the upgrade isolated in a commit/PR so reverting is trivial; note any
  lockfile/state changes that also need reverting (database migrations and
  protocol changes are not simple reverts).
- Document in the PR: current → target versions, breaking changes handled,
  codemods/manual edits, verification performed, rollback notes, and any
  follow-up work.
- Update the changelog and lockfile policy docs if the upgrade changes them.

## 6. Policy and ongoing maintenance

- Keep the lockfile committed and CI installs deterministic (`npm ci`,
  `npm install --frozen-lockfile`, `pip install -r` with hashes if used).
- Schedule regular minor/patch update windows; avoid year-long version gaps
  that turn one upgrade into five.
- Track EOL dates for runtimes and frameworks.
- Run advisory scans in CI (with a documented process for triage and exceptions).
- Record approved overrides and pins with a reason and expiry/review date.

## Review checklist

- [ ] Changelog/release notes read through every major version in scope.
- [ ] Only one major upgrade per PR where practical.
- [ ] Lockfile changed only through the package manager and reviewed.
- [ ] Removed APIs, config changes, and peer deps handled.
- [ ] Fresh install + tests + build pass; smoke test done for critical flows.
- [ ] Security advisories confirmed fixed (if applicable).
- [ ] Supply-chain checks done for new/unfamiliar packages.
- [ ] Rollback is a simple revert; documentation/changelog updated.

## Avoid

- Upgrading every dependency at once, then debugging a mountain of failures.
- Ignoring breaking changes because "the tests pass" — untested behavior can
  still change.
- Deleting the lockfile, hand-editing resolved versions, or disabling audit
  checks to get green.
- Adding `--force`/`--legacy-peer-deps` without understanding the peer conflict.
- Installing packages from unofficial mirrors, random tarballs, or install
  scripts you have not inspected.
- Running major upgrades on production without staging verification and a
  rollback plan.

## Done when

- The target version is installed via the package manager, with a reviewed
  lockfile diff and no unexplained peer/override hacks.
- Breaking changes are addressed in code/config and verified by tests, build,
  and smoke testing.
- The upgrade is documented with verification results and a clear rollback
  path.
