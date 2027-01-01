---
name: web-quality
description: Route web quality work in Skillforge Lite — WCAG accessibility audits, measurable performance budgets, SEO and metadata, and pragmatic frontend test strategy. Load when a page or web app needs review in one of these areas.
---

# Web quality bundle

Open this bundle when the task is about **the quality of a web page or frontend**
— accessibility, speed, search metadata, or tests. Pick the one skill that
matches the problem, then open its `SKILL.md`.

## Decision table

| Task | Primary skill | Skill file |
| --- | --- | --- |
| Audit a page, component, or flow against WCAG 2.2 AA and produce prioritized findings | `accessibility-audit` | `skills/web-quality/accessibility-audit/SKILL.md` |
| Set measurable Core Web Vitals budgets and make a page meet them | `web-performance-budget` | `skills/web-quality/web-performance-budget/SKILL.md` |
| Write or audit titles, descriptions, canonical URLs, robots directives, social cards, structured data, and sitemaps | `seo-metadata` | `skills/web-quality/seo-metadata/SKILL.md` |
| Choose or review a frontend test strategy across unit, component, integration, and end-to-end tests | `frontend-testing` | `skills/web-quality/frontend-testing/SKILL.md` |

## Skill notes

### `skills/web-quality/accessibility-audit/SKILL.md`

- **Use when:** reviewing UI code or a live page for keyboard access, focus
  order, screen-reader names, contrast, forms, motion, or target size.
- **Skip when:** you only need general interface-copy changes
  (`skills/writing/ux-microcopy/SKILL.md`).

### `skills/web-quality/web-performance-budget/SKILL.md`

- **Use when:** a site feels slow, Core Web Vitals need improvement, or a
  release needs a performance gate.
- **Covers:** LCP, INP, CLS, JavaScript weight, fonts, images, caching, and
  before/after measurement.

### `skills/web-quality/seo-metadata/SKILL.md`

- **Use when:** launching, revising, or reviewing pages for search and link
  previews.
- **Covers:** unique titles and descriptions, canonical URLs, robots
  directives, Open Graph/Twitter cards, JSON-LD, sitemap and robots.txt, and
  headings.

### `skills/web-quality/frontend-testing/SKILL.md`

- **Use when:** adding tests to a web app or reviewing a fragile frontend
  suite.
- **Note:** prefers user-facing queries and network mocks over snapshots and
  implementation-detail tests.

## License

All four skills are original, MIT-licensed work; each folder ships its own
`LICENSE` file.
