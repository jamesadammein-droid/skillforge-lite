---
name: web-performance-budget
description: Set measurable web performance budgets and make a page meet them. Use when a site feels slow, Core Web Vitals need improvement, or a release needs a performance gate — covering LCP, INP, CLS, JavaScript weight, fonts, images, caching, third parties, and before/after measurement.
---

# Web performance budget

Performance work fails when it is vague ("make it faster") or unbounded ("add
lazy loading everywhere"). This skill sets a numeric budget, measures a
baseline, removes the biggest costs first, and proves the result with the same
measurement.

Never claim an improvement without before/after numbers from the same setup.

## When to use

- A page or flow feels slow, jumps while loading, or lags on interaction.
- You need Core Web Vitals targets before a launch or redesign.
- A PR or feature needs a performance budget and a CI gate.
- You want a prioritized optimization plan instead of folklore.

For accessibility, use `skills/web-quality/accessibility-audit/SKILL.md`. For
frontend test strategy, use `skills/web-quality/frontend-testing/SKILL.md`.

## 1. Set the budget

Agree on numbers before optimizing. A safe starting budget for a content or
marketing page on mid-range mobile (4G / slow 4G):

| Metric | Budget (75th percentile) |
| --- | --- |
| LCP (Largest Contentful Paint) | ≤ 2.5 s |
| INP (Interaction to Next Paint) | ≤ 200 ms |
| CLS (Cumulative Layout Shift) | ≤ 0.1 |
| Initial JS transferred (compressed) | ≤ 170–250 KB depending on app type |
| Initial CSS transferred (compressed) | ≤ 50–80 KB |
| Web fonts | ≤ 2 families / ≤ 100 KB total, or system fonts |
| Largest hero image | ≤ 200–300 KB, correctly sized |
| Requests before first interaction | ≤ 40–50 |
| Third-party scripts | each justified, async/deferred, budgeted |

For dashboard/app pages, raise JS limits but keep the Web Vitals budgets.
Write the budget down in the repo (for example a `budget.json` or a PR
checklist) so it is enforceable.

## 2. Measure a baseline

Use the same conditions for every comparison:

- **Lab:** Lighthouse (mobile preset, throttled), WebPageTest, or local
  Performance panel. Record LCP, CLS, total blocking time, transferred bytes
  by resource type, and the top 5 slowest requests.
- **Field:** Chrome UX Report / Real User Monitoring / analytics if available.
  State the percentile and date range.
- **Interaction:** measure one representative interaction (open menu, filter
  list, submit form) with the Performance panel or `PerformanceObserver` for
  INP; include slow 4× CPU throttling for mobile.

Record: URL, device/CPU/network settings, tool version, timestamp, and raw
values. Save the artifact (trace, Lighthouse JSON) when possible.

## 3. Attack in impact order

### Images and media

- Serve modern formats (AVIF/WebP) with fallbacks and responsive `srcset` /
  `sizes`; never send a 2400px image to a 390px viewport.
- Set explicit `width`/`height` (or `aspect-ratio`) to prevent layout shift.
- Lazy-load below-the-fold images (`loading="lazy"`), but **do not** lazy-load
  the LCP image — prioritize it (`fetchpriority="high"`, preload if discovered
  late).
- Use a poster image for video; avoid autoplaying heavy media above the fold.

### Fonts

- Prefer system fonts. If custom fonts are required, subset, use `woff2`,
  `font-display: swap` (or `optional` for accuracy-sensitive layouts), and
  preload only the critical face.
- Limit weights and styles actually used; avoid invisible text flashes.

### JavaScript

- Measure JS cost by bundle, not just source size. Remove or defer anything not
  needed for first render.
- Code-split by route and interaction; lazy-load heavy widgets, editors, maps,
  and modals.
- Audit dependencies for a lighter alternative or tree-shakeable import; check
  duplicate packages.
- Move non-urgent work off the critical path (`requestIdleCallback`, dynamic
  `import()`, web workers for heavy computation).
- Break up long tasks (> 50 ms) to improve INP; yield to the main thread.

### CSS and render path

- Inline only truly critical CSS; defer the rest; avoid unused selectors and
  render-blocking imports.
- Reserve space for dynamic content, ads, embeds, and images to protect CLS.
- Avoid layout thrash from reading layout and then writing styles in loops.

### Network and caching

- Long-lived immutable caching for hashed assets; sensible `Cache-Control` for
  HTML.
- Compress with Brotli/gzip; use HTTP/2+; enable CDN edge caching where
  appropriate.
- Preconnect only to genuinely critical origins; every origin costs setup time.
- Defer or gate third-party tags (analytics, chat, A/B tools); load them after
  interaction or consent where possible, and re-measure their cost.

### Server and delivery

- Reduce TTFB (caching, fewer origin round trips, faster backend queries).
- Stream HTML when the shell can render before data is ready.
- Check redirect chains and 404s for critical assets.

## 4. Re-measure and report

Run the same measurement setup as the baseline and compare:

| Metric | Before | After | Budget | Status |
| --- | --- | --- | --- | --- |
| LCP | … | … | ≤ 2.5 s | pass/fail |
| INP | … | … | ≤ 200 ms | pass/fail |
| CLS | … | … | ≤ 0.1 | pass/fail |
| JS KB | … | … | ≤ budget | pass/fail |

Report caveats: lab vs field, variance, device/network assumptions, and any
metric not re-measured.

## 5. Keep it from regressing

- Add a Lighthouse CI (or equivalent) assertion for the chosen budget on key
  URLs.
- Add bundle-size checks (for example `size-limit` or a CI script) for JS/CSS.
- Budget third parties explicitly; new scripts require a budget review.
- Track field metrics after release.

## Avoid

- Optimizing without a baseline or re-measuring with different conditions.
- Lazy-loading the hero/LCP image or hiding content behind hydration for a
  better-looking score.
- Adding a heavy library for a small feature without checking bundle cost.
- Quoting one Lighthouse run as gospel; note variance and run multiple times.

## Done when

- A written budget exists with metric names, numbers, and percentile/conditions.
- Baseline and after measurements use the same setup and are recorded.
- Every budget miss is either fixed or documented with a reason and next step.
- A regression guard (CI check, budget file, or monitoring) is in place when the
  project supports it.
