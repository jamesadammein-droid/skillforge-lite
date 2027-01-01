"""Shared helpers for reading ``catalog.json`` and skill metadata.

Standard library only, Python 3.10+ compatible. Used by the discovery tools
(``find_skill.py``, ``install_skill.py``, ``build_catalog_page.py``) and tests.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


class CatalogError(Exception):
    """Raised when ``catalog.json`` is missing, unreadable, or malformed."""


def resolve_root(root: Path | str | None = None) -> Path:
    """Return the repository root for ``root`` (or this repository)."""
    return Path(root).resolve() if root is not None else REPO_ROOT


def load_catalog(root: Path | str | None = None) -> dict[str, Any]:
    """Load and lightly validate ``catalog.json`` under ``root``."""
    path = resolve_root(root) / "catalog.json"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise CatalogError(f"cannot read {path}: {exc}") from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise CatalogError(f"{path} is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise CatalogError(f"{path} must contain a JSON object at the top level")
    if not isinstance(data.get("categories"), list) or not isinstance(data.get("skills"), list):
        raise CatalogError(f"{path} must contain 'categories' and 'skills' lists")
    return data


def category_map(catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Return ``{category_id: category}`` for well-formed category entries."""
    result: dict[str, dict[str, Any]] = {}
    for category in catalog.get("categories", []):
        if isinstance(category, dict) and isinstance(category.get("id"), str):
            result[category["id"]] = category
    return result


def skill_directory(root: Path | str | None, entry: dict[str, Any]) -> Path:
    """Return the skill folder for a catalog entry."""
    rel = entry.get("path")
    if not isinstance(rel, str) or not rel:
        raise CatalogError("skill entry is missing a 'path'")
    return resolve_root(root) / rel


def read_skill_description(root: Path | str | None, entry: dict[str, Any]) -> str:
    """Read the frontmatter description from a skill's SKILL.md, or ''."""
    from tools.validate_skills import parse_frontmatter

    try:
        text = (skill_directory(root, entry) / "SKILL.md").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError, CatalogError):
        return ""
    frontmatter = parse_frontmatter(text) or {}
    return frontmatter.get("description", "").strip()


def searchable_attribution(entry: dict[str, Any]) -> str:
    """Flatten attribution fields into one string for searching."""
    attribution = entry.get("attribution")
    if not isinstance(attribution, dict):
        return ""
    parts = [str(attribution.get("author", "")), str(attribution.get("note", ""))]
    url = attribution.get("url")
    if isinstance(url, str):
        parts.append(url)
    return " ".join(part for part in parts if part)


def searchable_notes(entry: dict[str, Any]) -> str:
    """Flatten catalog notes into one string for searching."""
    notes = entry.get("notes")
    if not isinstance(notes, list):
        return ""
    return " ".join(str(note) for note in notes)
