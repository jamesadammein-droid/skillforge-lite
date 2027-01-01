---
name: readme-craft
description: Write or rewrite a project README that gets someone from zero to a working first result — a specific one-line promise, verified quickstart, install and configuration reference, usage examples, troubleshooting, contributing, and license. Use when creating a README for a new project or fixing a stale, bloated, or vague one.
---

# README craft

A README answers three questions in order: **What is this? How do I run it
right now? Where do I go next?** Optimize for the reader who just arrived and
for future you who forgot the details.

## When to use

- A new repository needs its README.
- An existing README is stale, generic, missing a working quickstart, or
  hides the point in badges and boilerplate.
- Preparing a project for release or open-sourcing.

For longer guides, references, and docs beyond the README, use
`skills/writing/technical-writing/SKILL.md`. For repository layout and
progressive-disclosure conventions across many skills, see this repo's own
`README.md` as an example.

## 1. Gather facts first

Before writing, verify from the repository itself:

- the project's actual purpose and audience (not aspirations);
- the supported runtime/language versions and package manager;
- install steps and the shortest path to a visible result (one command if
  possible);
- configuration options and defaults, from the actual code/schema;
- how to run tests, lint, and build;
- the license and contribution process;
- where deeper docs live, and current status/caveats.

If you cannot verify a command, run it or mark it clearly; never document an
install path nobody tests.

## 2. README structure

Use sections in roughly this order; drop any that do not earn their space:

1. **Title + one-liner** — project name and a concrete sentence about what it
   does and for whom. No "revolutionary" or "next-generation".
2. **Why / the problem** — 1–3 short paragraphs or a few bullets: the problem,
   the approach, what makes it different, and what it deliberately is not.
   Skip if the one-liner already says it.
3. **Quickstart** — the shortest verified path from clone to working result:
   prerequisites, install, and one runnable example with expected output.
4. **Installation** — package-manager commands and other supported methods
   (containers, binaries, source). State supported versions.
5. **Usage** — 2–4 realistic examples covering the primary use case and one
   important variation. Show inputs and outputs. Link to reference docs for the
   complete surface.
6. **Configuration** — table of options/env vars with type, default, required/
   optional, and description; link to a fuller reference when long.
7. **Project layout** (when non-obvious or multi-category) — a short tree or
   table pointing to key directories.
8. **Troubleshooting / FAQ** — real errors and their fixes; platform caveats.
9. **Contributing** — how to run tests, style expectations, PR process; link
   to CONTRIBUTING.md for detail.
10. **License** — license name, link to LICENSE, and any third-party/licensing
    caveats.
11. **Acknowledgements / attribution** — upstream projects or sources when
    relevant.

Optional, only when true and useful: status/roadmap, architecture diagram,
screenshots/GIFs (alt text included, kept current), badges (CI, version,
license — a few, not a wall).

## 3. Write it

- Put the quickstart early; people scan before they read.
- Use copy-pasteable fenced code blocks with language tags and expected
  output.
- Keep paragraphs short; prefer numbered steps for procedures and tables for
  options.
- Use the project's real vocabulary and consistent names (binary, package,
  config file, commands).
- State prerequisites explicitly (Node 22+, Python 3.10+, Docker, API key).
- Be honest about limitations, unverified licenses, or partially implemented
  features. Do not promise performance/security properties not actually checked.
- Use relative links within the repo (`docs/guide.md`, `LICENSE`,
  `CONTRIBUTING.md`) so links work on forks and offline.
- Keep badges and emoji purposeful; no marketing fluff or unrelated badges.
- Write for skimmers too: clear headings, a short table of contents for long
  READMEs, and scannable bullets.

## 4. Verify the README

- [ ] Run the quickstart from a clean checkout/fresh environment; compare output.
- [ ] Run every documented install/usage command or test it in CI/staging.
- [ ] Check every relative link and anchor exists; no broken images.
- [ ] Confirm config defaults, versions, and commands match the code.
- [ ] Check that a newcomer can state what the project does after reading the
      first screenful.
- [ ] No placeholder text, stale screenshots, "TODO", or copy-pasted template
      residue.

## Section checklist (what good looks like)

| Section | Test |
| --- | --- |
| One-liner | A stranger can repeat what it does after one read |
| Quickstart | Copy-paste works; expected result is shown |
| Usage | Covers the main job, not just a toy hello-world |
| Config | Every option has default, requirement, and effect |
| Troubleshooting | Lists at least one real error message and fix |
| License | Named, linked, with third-party caveats stated |
| Contributing | Commands for tests/lint are real and current |

## Output format

When asked to write or rewrite a README:

1. Deliver the full Markdown file (or a diff for small edits).
2. List any commands or links you could not verify and mark them.
3. Note missing facts you need from the author (version support, license,
   screenshots, deployment details).

## Avoid

- Badges before the project name or no explanation of what the project does.
- A giant feature list with no working quickstart.
- Copying the entire API reference into the README; link to docs instead.
- Installation instructions that only work on the author's machine.
- Claiming status, performance, or compatibility without evidence.
- Stale screenshots and "coming soon" placeholders left in releases.

## Done when

- The README's first screenful tells the reader what it is, who it's for, and
  how to try it.
- Quickstart, commands, config, and links are verified.
- License and third-party caveats are explicit, and contributing/test commands
  are current.
