---
name: git-hygiene
description: Keep Git history clean and safe — atomic commits with clear messages, focused branches, clean diffs without secrets or generated junk, sane rebase/merge practice, safe force-push rules, and recovery with reflog. Use when committing, preparing a PR branch, cleaning up history before review, or untangling a messy repository state.
---

# Git hygiene

History is for the people who will debug this change in six months. Make each
commit small, explain why it exists, and never put secrets or unrelated churn in
it. Protect shared history: rewriting is a local tool, not a default.

## When to use

- Committing work or preparing a branch for review.
- Cleaning up messy commits before opening or updating a PR.
- Recovering from a bad commit, merge, or accidental change.
- Setting repository conventions (messages, ignores, hooks, branch names).

For debugging a regression with history, use
`skills/engineering/debugging-playbook/SKILL.md` (`git bisect`). For reviewing a
diff, use `skills/engineering/code-review-checklist/SKILL.md`.

## Before committing

1. Run `git status` and inspect the whole staged diff (`git diff --cached`).
2. Confirm no secrets or local-only files are included: `.env`, keys, tokens,
   credentials, local databases, large binaries, build output, `node_modules`,
   editor folders, screenshots with private data.
3. Keep unrelated changes out. If a commit mixes a fix with formatting or a
   refactor, split it (`git add -p` / `git reset -p`).
4. Make sure the tree builds/tests at the commit when practical; at minimum,
   don't commit known-broken code with misleading messages.
5. Update `.gitignore` for any generated/local artifact that keeps appearing —
   never commit it "temporarily".

If a secret was committed, treat it as compromised: rotate/revoke it, then
clean history if needed. Removing the file in a later commit is not enough.

## Commit messages

Use a consistent, readable format:

```text
<type or area>: <imperative summary, ≤ 72 chars>

Why this change is needed and what it affects. Wrap at ~72 columns.
Note migration steps, risks, or follow-ups. Reference the issue:
Closes #123.
```

Guidelines:

- Imperative mood: "Add retry to webhook sender", not "Added" / "Adds".
- Subject explains the what; body explains the why and anything surprising.
- One logical change per commit; if the subject needs "and", consider splitting.
- No "fix", "wip", "final", "stuff" as the whole message.
- Follow the repository's existing convention (Conventional Commits, ticket
  prefix, etc.) when one exists.

## Branching and syncing

- Branch from the current default branch with a descriptive name
  (`fix/session-timeout`, `feat/csv-export`).
- Keep branches short-lived and focused; rebase or merge the base branch in
  regularly to avoid a giant conflict at the end.
- Prefer fast-forward/clean merges on your own feature branch. Match team policy
  for merge commits vs squash vs rebase.

## Rewriting history safely

Rules of thumb:

- **Local, unpublished commits:** rewrite freely — amend, reorder, squash,
  reword (`git commit --amend`, `git rebase -i`).
- **Pushed shared branches** (`main`, release branches, long-lived team
  branches): do **not** force-push. Add new commits instead.
- **Your own remote feature branch:** force-push only when the team allows it
  and you are certain no one else is working on it. Use
  `git push --force-with-lease` (never plain `--force`), and tell reviewers when
  the branch was rewritten.
- Never rewrite history that has been merged or tagged for release.
- Sign or verify commits when the project requires it; configure identity
  locally if the repo needs a specific author.

## Untangling common messes

- **Forgot a file / wrong message:** stage it, then `git commit --amend` if not
  shared.
- **Accidental commit on the wrong branch:** create the right branch at the
  current HEAD (`git branch right-branch`), checkout the correct branch and
  reset it to its previous commit; cherry-pick or move commits as needed.
- **Uncommitted work needs to switch branches:** use `git stash push -m` and
  `git stash pop`; or commit to a temporary branch — never discard work with
  `git checkout -- .` / `git reset --hard` unless the user explicitly asks.
- **Bad merge conflict:** use `git status` to list stages; resolve with intent,
  run tests, then `git add` and continue; `git merge --abort` / `git rebase
  --abort` returns to the prior state.
- **Lost commit after reset/rebase:** `git reflog` finds the old tip; create a
  branch there (`git branch recovery <sha>`).
- **Accidental reset/delete of uncommitted work:** check editor local history
  and stashes first; avoid further destructive commands.

Never run destructive commands (`reset --hard`, `clean -fd`, force-push,
`filter-repo`, history rewriting) without confirming what will be lost and
having a recovery path. When the user is unsure, inspect first and ask.

## Before opening or updating a PR

- [ ] Branch is up to date with the base branch and CI is running on it.
- [ ] Commits are coherent and messages explain intent; no WIP noise if the
      project expects clean history.
- [ ] No secrets, generated junk, or unrelated formatting in the diff.
- [ ] PR description states what changed, why, how it was tested, and any
      migration/rollback notes.
- [ ] Large changes are split into reviewable pieces or logically ordered
      commits.

## Recovery references

- `git log --oneline --graph --decorate --all` — see where branches point.
- `git reflog` — recent HEAD movements.
- `git diff <base>...HEAD` — what a PR actually changes.
- `git show <sha>` / `git blame <file>` — inspect a commit and line history.

## Done when

- The diff contains only intended changes, with no secrets or junk.
- Commit messages and granularity would make sense to a future maintainer.
- Shared history is untouched; any rewrite was local or explicitly safe
  (`--force-with-lease`) with a clear reason.
- Recovery options were considered before any destructive command.
