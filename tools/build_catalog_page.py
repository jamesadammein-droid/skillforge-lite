"""Generate ``docs/catalog.html`` from ``catalog.json``.

The page is a single self-contained HTML file with inline CSS and JavaScript:
no CDNs, fonts, analytics, or network requests. Every skill card is rendered
statically in the HTML (so the page is useful without JavaScript and easy to
scan), and a small inline script filters the cards by search text, category,
source, and license status.

Examples::

    python tools/build_catalog_page.py            # write docs/catalog.html
    python tools/build_catalog_page.py --check    # fail if the page is stale
    python tools/build_catalog_page.py --root DIR

Standard library only, Python 3.10+ compatible.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.catalog_index import (  # noqa: E402
    CatalogError,
    category_map,
    load_catalog,
    read_skill_description,
    resolve_root,
    searchable_attribution,
    searchable_notes,
)

DEFAULT_PAGE = Path("docs") / "catalog.html"


def _e(value: Any) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def _shorten(text: str, limit: int = 260) -> str:
    text = " ".join(str(text).split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def _license_label(entry: dict[str, Any]) -> str:
    license_id = str(entry.get("license", "unverified"))
    status = str(entry.get("license_status", "unknown"))
    if license_id == "unverified" or status == "unknown":
        return "unverified"
    if status == "declared":
        return f"{license_id} (declared)"
    return str(license_id)


def _license_class(entry: dict[str, Any]) -> str:
    status = str(entry.get("license_status", "unknown"))
    if status in {"verified", "declared"}:
        return status
    return "unknown"


def _source_class(entry: dict[str, Any]) -> str:
    return "original" if entry.get("source") == "original" else "third-party"


def _search_text(
    entry: dict[str, Any],
    description: str,
    category_title: str,
    category_description: str,
) -> str:
    parts = [
        str(entry.get("name", "")),
        description,
        str(entry.get("category", "")),
        category_title,
        category_description,
        str(entry.get("source", "")),
        str(entry.get("status", "")),
        str(entry.get("license", "")),
        str(entry.get("license_status", "")),
        str(entry.get("license_evidence", "")),
        searchable_attribution(entry),
        searchable_notes(entry),
    ]
    return " ".join(part for part in parts if part).lower()


def _render_card(
    entry: dict[str, Any],
    description: str,
    category_title: str,
    category_description: str,
) -> str:
    name = str(entry.get("name", ""))
    entrypoint = str(entry.get("entrypoint", ""))
    category = str(entry.get("category", ""))
    source = str(entry.get("source", ""))
    status = str(entry.get("status", ""))
    license_id = str(entry.get("license", "unverified"))
    license_status = str(entry.get("license_status", "unknown"))
    evidence = str(entry.get("license_evidence", ""))
    attribution = entry.get("attribution") if isinstance(entry.get("attribution"), dict) else {}
    author = str(attribution.get("author", ""))
    url = attribution.get("url")
    note = str(attribution.get("note", ""))
    notes = entry.get("notes") if isinstance(entry.get("notes"), list) else []
    search_text = _search_text(entry, description, category_title, category_description)

    badges = [
        f'<span class="badge source-{_source_class(entry)}">{_e(source)}</span>',
        f'<span class="badge license-{_license_class(entry)}">{_e(_license_label(entry))}</span>',
    ]
    if status and status != "active":
        badges.append(f'<span class="badge status">{_e(status)}</span>')

    meta_parts = [f"<span><strong>Category:</strong> {_e(category_title)}</span>"]
    if author:
        if isinstance(url, str) and url:
            meta_parts.append(
                f'<span><strong>Author:</strong> <a href="{_e(url)}" rel="noopener noreferrer">{_e(author)}</a></span>'
            )
        else:
            meta_parts.append(f"<span><strong>Author:</strong> {_e(author)}</span>")
    if license_status != "unknown":
        meta_parts.append(
            f"<span><strong>License:</strong> {_e(license_id)} ({_e(license_status)})</span>"
        )

    evidence_html = (
        f'<p class="evidence"><strong>License evidence:</strong> {_e(_shorten(evidence, 220))}</p>'
        if evidence
        else ""
    )
    attribution_html = (
        f'<p class="attribution-note">{_e(note)}</p>' if note else ""
    )
    notes_html = ""
    if notes:
        items = "".join(f"<li>{_e(note)}</li>" for note in notes)
        notes_html = f'<details class="notes"><summary>Notes ({len(notes)})</summary><ul>{items}</ul></details>'

    return f"""      <article class="card" data-category="{_e(category)}" data-source="{_e(source)}" data-license="{_e(license_status)}" data-status="{_e(status)}" data-search="{_e(search_text)}">
        <div class="card-top">
          <h3><a href="../{_e(entrypoint)}">{_e(name)}</a></h3>
          <div class="badges">{''.join(badges)}</div>
        </div>
        <p class="description">{_e(description) if description else '<span class="muted">No description in SKILL.md.</span>'}</p>
        <p class="meta">{' · '.join(meta_parts)}</p>
        {attribution_html}
        {evidence_html}
        {notes_html}
        <p class="paths"><a href="../{_e(entrypoint)}">{_e(entrypoint)}</a></p>
      </article>"""


def render_catalog_page(root: Path | str | None, catalog: dict[str, Any]) -> str:
    """Return the complete HTML page for ``catalog``."""
    repo_root = resolve_root(root)
    categories = [category for category in catalog.get("categories", []) if isinstance(category, dict)]
    skills = [skill for skill in catalog.get("skills", []) if isinstance(skill, dict)]

    by_category: dict[str, list[dict[str, Any]]] = {}
    for entry in skills:
        by_category.setdefault(str(entry.get("category", "")), []).append(entry)

    total = len(skills)
    verified = sum(1 for entry in skills if entry.get("license_status") == "verified")
    declared = sum(1 for entry in skills if entry.get("license_status") == "declared")
    unknown = sum(1 for entry in skills if entry.get("license_status") == "unknown")
    originals = sum(1 for entry in skills if entry.get("source") == "original")
    third_party = sum(1 for entry in skills if entry.get("source") == "third-party")

    category_options = "".join(
        f'<option value="{_e(category.get("id", ""))}">{_e(category.get("title", category.get("id", "")))}</option>'
        for category in categories
    )

    sections: list[str] = []
    for category in categories:
        category_id = str(category.get("id", ""))
        title = str(category.get("title", category_id))
        description = str(category.get("description", ""))
        bundle = str(category.get("bundle", ""))
        entries = by_category.get(category_id, [])
        cards = []
        for entry in entries:
            skill_description = read_skill_description(repo_root, entry)
            cards.append(
                _render_card(entry, skill_description, title, description)
            )
        cards_html = "\n".join(cards) if cards else '      <p class="muted">No skills registered in this category yet.</p>'
        sections.append(
            f"""    <section class="category" data-category-section="{_e(category_id)}">
      <div class="category-head">
        <div>
          <h2>{_e(title)} <span class="count">· {len(entries)} skill{'s' if len(entries) != 1 else ''}</span></h2>
          <p>{_e(description)}</p>
        </div>
        <a class="bundle-link" href="../{_e(bundle)}">{_e(bundle)}</a>
      </div>
      <div class="grid">
{cards_html}
      </div>
    </section>"""
        )

    page_title = f"{catalog.get('title') or catalog.get('name') or 'Skillforge'} catalog"
    lede = (
        f"{total} skills in {len(categories)} categories — {originals} original MIT, "
        f"{third_party} imported third-party. Search or filter the catalog, then open a skill's "
        "SKILL.md or its category bundle."
    )
    name = str(catalog.get("name", "skillforge"))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>{_e(page_title)}</title>
  <style>
    :root {{
      --bg: #f6f5f1;
      --surface: #ffffff;
      --ink: #1b1c1a;
      --muted: #5d5f59;
      --line: #dcdad2;
      --line-strong: #c4c2b8;
      --accent: #1d5c48;
      --accent-ink: #ffffff;
      --ok-bg: #e2f1e8;
      --ok-ink: #14513a;
      --warn-bg: #f8edd5;
      --warn-ink: #6b4c0c;
      --bad-bg: #f6e0dc;
      --bad-ink: #7a2a1e;
      --orig-bg: #dcebf5;
      --orig-ink: #1c4d6b;
      --tp-bg: #eae9e4;
      --tp-ink: #45463f;
      --radius: 10px;
      --shadow: 0 1px 2px rgba(20, 22, 18, 0.05);
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #131411;
        --surface: #1c1e1a;
        --ink: #ecebe4;
        --muted: #a6a79d;
        --line: #2f322b;
        --line-strong: #454941;
        --accent: #8fd3b5;
        --accent-ink: #0f1a14;
        --ok-bg: #17362a;
        --ok-ink: #a9e5c7;
        --warn-bg: #3a2f17;
        --warn-ink: #f0d090;
        --bad-bg: #3d211c;
        --bad-ink: #f0b0a3;
        --orig-bg: #1b3344;
        --orig-ink: #b4daf1;
        --tp-bg: #2c2f29;
        --tp-ink: #cbccc2;
        --shadow: none;
      }}
    }}
    * {{ box-sizing: border-box; }}
    html {{ background: var(--bg); }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font: 16px/1.55 ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }}
    a {{ color: var(--accent); text-underline-offset: 2px; }}
    a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, summary:focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 2px;
      border-radius: 4px;
    }}
    .wrap {{ width: min(1180px, 100% - 2.5rem); margin: 0 auto; }}
    .hero {{ padding: 3rem 0 1.5rem; }}
    .eyebrow {{
      margin: 0 0 0.4rem;
      font-size: 0.78rem;
      font-weight: 650;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--accent);
    }}
    h1 {{ margin: 0 0 0.6rem; font-size: clamp(1.9rem, 4vw, 2.7rem); line-height: 1.1; letter-spacing: -0.02em; }}
    .lede {{ margin: 0 0 1.2rem; max-width: 68ch; color: var(--muted); font-size: 1.02rem; }}
    .stats {{ display: flex; flex-wrap: wrap; gap: 0.5rem 0.75rem; padding: 0; margin: 0; list-style: none; }}
    .stat {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 999px;
      padding: 0.28rem 0.75rem;
      font-size: 0.86rem;
      color: var(--muted);
    }}
    .stat strong {{ color: var(--ink); font-weight: 650; }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      align-items: flex-end;
      gap: 0.85rem;
      padding: 1rem;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      margin: 1.25rem 0 0.85rem;
    }}
    .field {{ display: flex; flex-direction: column; gap: 0.3rem; min-width: 10rem; }}
    .field.grow {{ flex: 1 1 16rem; }}
    .field label {{ font-size: 0.78rem; font-weight: 650; color: var(--muted); }}
    input[type="search"], select {{
      font: inherit;
      color: var(--ink);
      background: var(--bg);
      border: 1px solid var(--line-strong);
      border-radius: 7px;
      padding: 0.52rem 0.65rem;
      min-height: 2.55rem;
    }}
    input[type="search"] {{ width: 100%; }}
    button {{
      font: inherit;
      font-weight: 600;
      color: var(--accent-ink);
      background: var(--accent);
      border: 1px solid transparent;
      border-radius: 7px;
      padding: 0.52rem 0.95rem;
      min-height: 2.55rem;
      cursor: pointer;
    }}
    .results {{ margin: 0 0 1.6rem; color: var(--muted); font-size: 0.9rem; }}
    .category {{ margin: 0 0 2.4rem; }}
    .category-head {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: baseline;
      gap: 0.4rem 1.2rem;
      border-bottom: 1px solid var(--line-strong);
      padding-bottom: 0.55rem;
      margin-bottom: 1rem;
    }}
    .category-head h2 {{ margin: 0 0 0.2rem; font-size: 1.35rem; letter-spacing: -0.01em; }}
    .category-head .count {{ font-size: 0.9rem; font-weight: 500; color: var(--muted); }}
    .category-head p {{ margin: 0; color: var(--muted); max-width: 70ch; font-size: 0.94rem; }}
    .bundle-link {{ font-size: 0.84rem; white-space: nowrap; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 1rem; }}
    .card {{
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      padding: 1rem 1.05rem;
      box-shadow: var(--shadow);
    }}
    .card-top {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-start; gap: 0.45rem; }}
    .card h3 {{ margin: 0; font-size: 1.08rem; line-height: 1.25; word-break: break-word; }}
    .card h3 a {{ color: var(--ink); text-decoration: none; }}
    .card h3 a:hover {{ color: var(--accent); text-decoration: underline; }}
    .badges {{ display: flex; flex-wrap: wrap; gap: 0.3rem; }}
    .badge {{
      display: inline-block;
      border-radius: 999px;
      padding: 0.12rem 0.55rem;
      font-size: 0.74rem;
      font-weight: 650;
      line-height: 1.5;
      white-space: nowrap;
    }}
    .source-original {{ background: var(--orig-bg); color: var(--orig-ink); }}
    .source-third-party {{ background: var(--tp-bg); color: var(--tp-ink); }}
    .license-verified {{ background: var(--ok-bg); color: var(--ok-ink); }}
    .license-declared {{ background: var(--warn-bg); color: var(--warn-ink); }}
    .license-unknown {{ background: var(--bad-bg); color: var(--bad-ink); }}
    .badge.status {{ background: var(--warn-bg); color: var(--warn-ink); }}
    .description {{ margin: 0; font-size: 0.93rem; }}
    .meta {{ margin: 0; font-size: 0.8rem; color: var(--muted); }}
    .meta strong {{ color: var(--ink); font-weight: 600; }}
    .attribution-note, .evidence {{ margin: 0; font-size: 0.8rem; color: var(--muted); }}
    .evidence {{ border-left: 2px solid var(--line-strong); padding-left: 0.55rem; }}
    .paths {{ margin: auto 0 0; padding-top: 0.35rem; font-size: 0.8rem; word-break: break-word; }}
    .notes {{ font-size: 0.8rem; color: var(--muted); }}
    .notes summary {{ cursor: pointer; font-weight: 600; color: var(--ink); }}
    .notes ul {{ margin: 0.35rem 0 0; padding-left: 1.1rem; }}
    .muted {{ color: var(--muted); }}
    footer {{ border-top: 1px solid var(--line); padding: 1.4rem 0 2.2rem; color: var(--muted); font-size: 0.84rem; }}
    [hidden] {{ display: none !important; }}
    @media (max-width: 560px) {{
      .wrap {{ width: min(1180px, 100% - 1.5rem); }}
      .hero {{ padding-top: 2rem; }}
      .grid {{ grid-template-columns: 1fr; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      * {{ scroll-behavior: auto !important; transition: none !important; animation: none !important; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <p class="eyebrow">Skillforge</p>
      <h1>Skill catalog</h1>
      <p class="lede">{_e(lede)}</p>
      <ul class="stats" aria-label="Catalog statistics">
        <li class="stat"><strong>{total}</strong> skills</li>
        <li class="stat"><strong>{len(categories)}</strong> categories</li>
        <li class="stat"><strong>{originals}</strong> original MIT</li>
        <li class="stat"><strong>{third_party}</strong> third-party</li>
        <li class="stat"><strong>{verified}</strong> verified licenses</li>
        <li class="stat"><strong>{declared}</strong> declared</li>
        <li class="stat"><strong>{unknown}</strong> unverified</li>
      </ul>
    </header>

    <section class="controls" aria-label="Search and filters">
      <div class="field grow">
        <label for="search">Search skills</label>
        <input id="search" type="search" placeholder="e.g. accessibility, migration, microcopy" autocomplete="off" spellcheck="false">
      </div>
      <div class="field">
        <label for="category-filter">Category</label>
        <select id="category-filter">
          <option value="">All categories</option>
          {category_options}
        </select>
      </div>
      <div class="field">
        <label for="source-filter">Source</label>
        <select id="source-filter">
          <option value="">All sources</option>
          <option value="original">original</option>
          <option value="third-party">third-party</option>
        </select>
      </div>
      <div class="field">
        <label for="license-filter">License status</label>
        <select id="license-filter">
          <option value="">All license statuses</option>
          <option value="verified">verified</option>
          <option value="declared">declared</option>
          <option value="unknown">unverified</option>
        </select>
      </div>
      <button id="reset" type="button">Reset</button>
    </section>
    <p class="results" id="result-count" role="status" aria-live="polite">Showing {total} of {total} skills</p>

    <main id="catalog">
{chr(10).join(sections)}
    </main>

    <footer>
      Generated from <code>catalog.json</code> by <code>tools/build_catalog_page.py</code> — do not edit by hand.
      License facts live in <code>catalog.json</code>; unverified third-party skills must not be redistributed as MIT.
      This page makes no network requests.
    </footer>
  </div>

  <script>
    (function () {{
      var cards = Array.prototype.slice.call(document.querySelectorAll('.card'));
      var sections = Array.prototype.slice.call(document.querySelectorAll('.category'));
      var search = document.getElementById('search');
      var category = document.getElementById('category-filter');
      var source = document.getElementById('source-filter');
      var license = document.getElementById('license-filter');
      var reset = document.getElementById('reset');
      var count = document.getElementById('result-count');
      var total = cards.length;

      function apply() {{
        var tokens = search.value.trim().toLowerCase().split(/\\s+/).filter(Boolean);
        var visible = 0;
        cards.forEach(function (card) {{
          var haystack = card.getAttribute('data-search') || '';
          var match = tokens.every(function (token) {{
            return haystack.indexOf(token) !== -1;
          }});
          if (category.value && card.getAttribute('data-category') !== category.value) {{ match = false; }}
          if (source.value && card.getAttribute('data-source') !== source.value) {{ match = false; }}
          if (license.value && card.getAttribute('data-license') !== license.value) {{ match = false; }}
          card.hidden = !match;
          if (match) {{ visible += 1; }}
        }});
        sections.forEach(function (section) {{
          var shown = section.querySelector('.card:not([hidden])');
          section.hidden = !shown;
        }});
        count.textContent = 'Showing ' + visible + ' of ' + total + ' skills';
      }}

      [search, category, source, license].forEach(function (element) {{
        element.addEventListener('input', apply);
        element.addEventListener('change', apply);
      }});
      reset.addEventListener('click', function () {{
        search.value = '';
        category.value = '';
        source.value = '';
        license.value = '';
        apply();
        search.focus();
      }});
      apply();
    }})();
  </script>
</body>
</html>
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="build_catalog_page.py",
        description="Generate docs/catalog.html from catalog.json.",
    )
    parser.add_argument("--root", metavar="DIR", help="repository root (default: this repository)")
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the checked-in docs/catalog.html matches the generated page",
    )
    parser.add_argument(
        "--output",
        metavar="FILE",
        help="write the page to FILE instead of docs/catalog.html under the root",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        catalog = load_catalog(args.root)
    except CatalogError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    root = resolve_root(args.root)
    page = render_catalog_page(root, catalog)
    target = Path(args.output).expanduser().resolve() if args.output else root / DEFAULT_PAGE

    if args.check:
        try:
            existing = target.read_text(encoding="utf-8")
        except OSError:
            print(
                f"catalog page is missing: {target}; run 'python tools/build_catalog_page.py'",
                file=sys.stderr,
            )
            return 1
        if existing != page:
            print(
                f"catalog page is out of date: {target}; run 'python tools/build_catalog_page.py'",
                file=sys.stderr,
            )
            return 1
        print(f"catalog page is up to date: {target}")
        return 0

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page, encoding="utf-8", newline="\n")
    skills = sum(1 for entry in catalog.get("skills", []) if isinstance(entry, dict))
    print(f"wrote {target} ({len(page.encode('utf-8'))} bytes, {skills} skills)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
