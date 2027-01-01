"""Search and filter skillforge's catalog from the command line.

Examples::

    python tools/find_skill.py "accessibility"
    python tools/find_skill.py --category engineering --source original
    python tools/find_skill.py --license-status unverified --json
    python tools/find_skill.py --list-categories
    python tools/find_skill.py --list-skills

Standard library only, no dependencies. Query tokens are matched
case-insensitively across the skill name, SKILL.md description, category,
attribution, notes, license, source, and status. Every query token must match
at least one field (AND semantics); results are ranked by where the terms hit.
"""

from __future__ import annotations

import argparse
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
    searchable_attribution,
    searchable_notes,
)

VALID_SOURCES = ("original", "third-party")
VALID_STATUSES = ("active", "reconstructed", "pending")
VALID_LICENSE_STATUSES = ("verified", "declared", "unknown", "unverified")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="find_skill.py",
        description="Search and filter the skillforge catalog.",
    )
    parser.add_argument("query", nargs="*", help="keywords to search for (all tokens must match)")
    parser.add_argument("--root", metavar="DIR", help="repository root (default: this repository)")
    parser.add_argument("--category", help="only skills in this category id")
    parser.add_argument("--source", choices=VALID_SOURCES, help="filter by source")
    parser.add_argument("--status", choices=VALID_STATUSES, help="filter by skill status")
    parser.add_argument(
        "--license-status",
        choices=VALID_LICENSE_STATUSES,
        help="filter by license status ('unverified' is an alias for 'unknown')",
    )
    parser.add_argument(
        "--verified-only",
        action="store_true",
        help="shortcut for --license-status verified",
    )
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument("--list-categories", action="store_true", help="list categories and exit")
    parser.add_argument("--list-skills", action="store_true", help="list skills matching filters")
    return parser


def _matches_filters(
    entry: dict[str, Any],
    *,
    category: str | None,
    source: str | None,
    status: str | None,
    license_status: str | None,
    verified_only: bool,
) -> bool:
    if category is not None and entry.get("category") != category:
        return False
    if source is not None and entry.get("source") != source:
        return False
    if status is not None and entry.get("status") != status:
        return False
    if license_status is not None and entry.get("license_status") != license_status:
        return False
    if verified_only and entry.get("license_status") != "verified":
        return False
    return True


def _score_skill(
    entry: dict[str, Any],
    description: str,
    categories: dict[str, dict[str, Any]],
    query: str,
    tokens: list[str],
) -> int | None:
    """Return a relevance score, or ``None`` if any token is missing."""
    category_id = str(entry.get("category", ""))
    category = categories.get(category_id, {})
    fields: list[tuple[str, int]] = [
        (str(entry.get("name", "")).lower(), 50),
        (description.lower(), 15),
        (category_id.lower(), 10),
        (str(category.get("title", "")).lower(), 10),
        (str(category.get("description", "")).lower(), 6),
        (searchable_attribution(entry).lower(), 6),
        (searchable_notes(entry).lower(), 6),
        (" ".join(
            str(entry.get(key, ""))
            for key in ("license", "license_status", "source", "status", "entrypoint")
        ).lower(), 3),
    ]
    total = 0
    for token in tokens:
        best = 0
        for text, weight in fields:
            if token in text:
                best = max(best, weight)
        if best == 0:
            return None
        total += best
    name = str(entry.get("name", "")).lower()
    if query and query in name:
        total += 30
    if query and query in description.lower():
        total += 10
    return total


def search_skills(
    catalog: dict[str, Any],
    root: Path | str | None,
    query: str,
    *,
    category: str | None = None,
    source: str | None = None,
    status: str | None = None,
    license_status: str | None = None,
    verified_only: bool = False,
) -> list[tuple[dict[str, Any], str, int]]:
    """Return ``(entry, description, score)`` tuples ranked for ``query``."""
    categories = category_map(catalog)
    normalized = " ".join(query.lower().split())
    tokens = normalized.split()
    results: list[tuple[dict[str, Any], str, int]] = []
    for entry in catalog.get("skills", []):
        if not isinstance(entry, dict):
            continue
        if not _matches_filters(
            entry,
            category=category,
            source=source,
            status=status,
            license_status=license_status,
            verified_only=verified_only,
        ):
            continue
        description = read_skill_description(root, entry)
        score = _score_skill(entry, description, categories, normalized, tokens)
        if score is None:
            continue
        results.append((entry, description, score))
    results.sort(key=lambda item: (-item[2], str(item[0].get("name", ""))))
    return results


def _entry_json(entry: dict[str, Any], description: str, score: int | None) -> dict[str, Any]:
    data = dict(entry)
    data["description"] = description
    if score is not None:
        data["score"] = score
    return data


def _shorten(text: str, limit: int = 132) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def _print_human(
    results: list[tuple[dict[str, Any], str, int]],
    *,
    query: str,
    filtered: bool,
    stream: Any = None,
) -> None:
    stream = stream or sys.stdout
    if query:
        header = f'{len(results)} skill(s) matching "{query}"'
    elif filtered:
        header = f"{len(results)} skill(s) matching filters"
    else:
        header = f"{len(results)} skill(s)"
    print(header, file=stream)
    if not results:
        print("  Try a broader keyword or check --category / --license-status.", file=stream)
        return
    for entry, description, _score in results:
        name = entry.get("name", "?")
        category = entry.get("category", "?")
        source = entry.get("source", "?")
        status = entry.get("status", "?")
        license_id = entry.get("license", "unverified")
        license_status = entry.get("license_status", "unknown")
        status_note = "" if status == "active" else f" · {status}"
        print(
            f"  {name}  [{category}]  {source} · {license_id} ({license_status}){status_note}",
            file=stream,
        )
        print(f"    {entry.get('entrypoint', '')}", file=stream)
        if description:
            print(f"    {_shorten(description)}", file=stream)


def run(args: argparse.Namespace) -> int:
    try:
        catalog = load_catalog(args.root)
    except CatalogError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    for name, value, valid in (
        ("--category", args.category, None),
        ("--source", args.source, VALID_SOURCES),
        ("--status", args.status, VALID_STATUSES),
        ("--license-status", args.license_status, VALID_LICENSE_STATUSES),
    ):
        if value is None:
            continue
        if valid is not None and value not in valid:
            print(f"error: {name} must be one of {', '.join(valid)} (got {value!r})", file=sys.stderr)
            return 2

    categories = category_map(catalog)
    if args.category is not None and args.category not in categories:
        print(
            f"error: unknown category {args.category!r}; known: {', '.join(sorted(categories))}",
            file=sys.stderr,
        )
        return 2

    license_status = args.license_status
    if license_status == "unverified":
        license_status = "unknown"

    if license_status is not None and args.verified_only and license_status != "verified":
        print("error: --verified-only conflicts with --license-status", file=sys.stderr)
        return 2

    query = " ".join(args.query).strip()
    filtered = any(
        [
            args.category,
            args.source,
            args.status,
            license_status,
            args.verified_only,
        ]
    )

    if args.list_categories:
        counts: dict[str, int] = {}
        for entry in catalog.get("skills", []):
            if isinstance(entry, dict):
                counts[str(entry.get("category", ""))] = counts.get(str(entry.get("category", "")), 0) + 1
        items = []
        for category in catalog.get("categories", []):
            if not isinstance(category, dict):
                continue
            item = dict(category)
            item["skill_count"] = counts.get(str(category.get("id", "")), 0)
            items.append(item)
        if args.json:
            print(json.dumps({"count": len(items), "categories": items}, indent=2, ensure_ascii=False))
        else:
            print(f"{len(items)} category/categories", file=sys.stdout)
            for item in items:
                print(
                    f"  {item.get('id')}  ({item.get('skill_count')} skills)  {item.get('title', '')}  -> {item.get('bundle', '')}",
                    file=sys.stdout,
                )
        return 0

    if not query and not filtered and not args.list_skills:
        print(
            "error: provide a search query, a filter, --list-categories, or --list-skills; "
            "try --help",
            file=sys.stderr,
        )
        return 2

    results = search_skills(
        catalog,
        args.root,
        query,
        category=args.category,
        source=args.source,
        status=args.status,
        license_status=license_status,
        verified_only=args.verified_only,
    )

    if args.json:
        payload = {
            "query": query,
            "count": len(results),
            "results": [
                _entry_json(entry, description, None if args.list_skills and not query else score)
                for entry, description, score in results
            ],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        _print_human(results, query=query, filtered=filtered)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
