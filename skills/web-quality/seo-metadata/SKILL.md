---
name: seo-metadata
description: Write and audit the on-page SEO and metadata for a page or site — unique titles and meta descriptions, canonical URLs, robots directives, Open Graph and Twitter cards, JSON-LD structured data, sitemap and robots.txt, headings, internal links, and hreflang. Use when launching, revising, or reviewing pages for search and link previews.
---

# SEO metadata

Make each page easy for search engines and link unfurlers to understand, and
make the metadata honest: every tag should describe what is actually on the
page. White-hat only — no cloaking, hidden text, doorway pages, fake reviews, or
keyword stuffing.

## When to use

- A new page, route, or site needs titles, descriptions, social cards, and
  structured data.
- Search or social previews look wrong, duplicated, or stale.
- You are auditing metadata before launch or during a content migration.

For page copy itself, pair with `skills/writing/ux-microcopy/SKILL.md` or
`skills/writing/technical-writing/SKILL.md`. For performance effects of
tracking tags, use `skills/web-quality/web-performance-budget/SKILL.md`.

## 1. Inventory the pages

List every URL or template with: primary intent/topic, target audience, page
type (home, product, article, docs, category, legal, utility), language and
locale, and whether it should be indexed at all. Utility pages (login, search
results, cart, staging, thank-you pages) usually should be `noindex`.

Check for duplicates: trailing-slash variants, query-parameter variants,
`http`/`https`, `www`/non-`www`, uppercase paths. Decide one canonical form.

## 2. Titles and meta descriptions

**Title** (roughly 50–60 characters before truncation, but prioritize clarity
over exact length):

- Unique per page; lead with the specific page topic, then brand.
- Put the primary phrase early, but write for a person scanning results.
- Avoid boilerplate titles shared across dozens of pages.

**Meta description** (roughly 120–160 characters):

- Unique, specific to the page, and written as a genuine summary with a reason
  to click.
- It is a suggestion for snippets, not guaranteed; never stuff keywords.
- If a page has no description, search engines may pull random copy.

Deliver a table: URL, title (and character count), description (and character
count), notes.

## 3. Canonical, robots, and crawl control

- `<link rel="canonical" href="…">` on every indexable page: absolute URL,
  self-referencing where appropriate, normalized (lowercase host, chosen
  trailing-slash rule, no tracking params).
- Pagination and filters: canonicalize to the cleanest equivalent; use
  `noindex` for thin/duplicate filtered views rather than canonicalizing to a
  different page if the content differs.
- `robots` meta tag: use `index,follow` by default; use `noindex` (not only
  `robots.txt` disallow) to keep a page out of the index — a disallowed URL can
  still be indexed if linked.
- `robots.txt`: reference the sitemap, block only paths that truly should not
  be crawled; do not block CSS/JS needed to render.
- `sitemap.xml`: include canonical, indexable, 200-status URLs with accurate
  `lastmod`; exclude redirects, errors, `noindex` pages.

## 4. Social and preview metadata

- Open Graph: `og:title`, `og:description`, `og:url`, `og:image` (absolute,
  1200×630 recommended), `og:type`, and `og:site_name`.
- Twitter/X card: `twitter:card` (`summary_large_image` when an image fits),
  title/description/image when not covered by Open Graph.
- Ensure the preview image exists, is not text-only mush at small sizes, and
  has alt text in the page context where relevant.
- Test with the platforms' own sharing debuggers when available; remember they
  cache previews.

## 5. Structured data (JSON-LD)

- Use schema.org JSON-LD that matches the visible content: `Organization`,
  `WebSite`, `BreadcrumbList`, `Article`, `Product` + `Offer`, `FAQPage` only
  when the FAQ is actually on the page, `LocalBusiness`, etc.
- Required properties must be present and truthful; no fabricated ratings,
  prices, authors, or dates.
- Use absolute URLs; keep IDs stable (`@id`).
- Validate with a schema validator / Rich Results test; fix errors and explain
  warnings rather than ignoring them.

## 6. Content structure and links

- Exactly one meaningful `h1`; logical `h2`/`h3` hierarchy that mirrors the
  content — not a styling device.
- Descriptive internal links (anchor text explains the destination); avoid
  "click here". Keep important pages within a few clicks of navigation.
- Images: descriptive filenames and alt text where informative; decorative
  images use empty alt.
- Give pages enough substantive, original content to satisfy the search
  intent; do not inflate word counts with filler.
- For multi-language sites: reciprocal `hreflang` links including
  self-reference and an `x-default` where appropriate, with correct language
  and region codes.

## 7. Framework checklist

- **Rendering:** metadata must be present in the served HTML (or rendered
  consistently for bots that execute JS). Server-side rendering or static
  generation is safest for crawlers and social unfurlers.
- **SPA routing:** update title, description, canonical, and OG tags per route;
  avoid every route sharing the homepage metadata.
- **Status codes:** real 404s for missing pages, 301 for permanent moves, 302
  for temporary; never soft-404.
- **Redirects:** one hop, preserve query strings only when intended.

## Output format

1. **Metadata table** — URL/template, title, description, canonical, robots,
   OG/Twitter notes.
2. **Structured data** — JSON-LD block(s) or diffs per template, with
   validation result.
3. **Crawl files** — sitemap/robots changes if needed.
4. **Issues found** — duplicates, contradictions, broken canonicals, soft 404s,
   with severity and fix.
5. **Not done / assumptions** — anything that needs Search Console access,
   real content decisions, or human review.

## Avoid

- Keyword stuffing, hidden text, or writing titles for crawlers instead of
  people.
- Canonical tags pointing across unrelated pages just to concentrate ranking.
- Fake structured data (reviews, ratings, FAQ, availability) not visible on the
  page.
- Using `robots.txt` as a privacy mechanism; it does not hide pages.
- Copying the same title and description across all routes.

## Done when

- Every scoped URL has a unique title, description, canonical, and robots
  directive.
- Social preview tags resolve to working images and URLs.
- Structured data is present where useful, truthful, and validated.
- Sitemap/robots are consistent with canonical/indexable URLs.
