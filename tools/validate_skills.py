"""Validate the skillforge repository.

Checks performed (all standard library, no dependencies):

* ``catalog.json`` has the expected shape and schema version.
* Every category has a matching bundle at ``bundles/<id>/SKILL.md`` whose
  frontmatter name matches the category id.
* Every skill entry points at ``skills/<category>/<name>/SKILL.md``, that
  directory exists, and the SKILL.md frontmatter ``name`` matches.
* Frontmatter ``name``/``description`` are present and within sane limits.
* No skill directories exist on disk without being registered in the catalog,
  and no registered skill is missing from disk (unless status is ``pending``).
* Every category directory on disk is registered; stray files are rejected.
* The router mentions every bundle, and each bundle mentions every skill in its
  category (by full path, so agents can open the file directly).
* README.md mentions every skill and bundle path.
* Paths referenced in the router, bundles, and README exist.
* License policy: original skills must be verified SPDX; third-party skills
  with ``license: unverified`` produce a warning, or an error with
  ``--strict-licenses``; ``license_status: verified`` requires a LICENSE /
  COPYING / NOTICE file inside the skill directory.

Run ``python tools/validate_skills.py --help`` for options.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent

SCHEMA_VERSION = 1
MAX_NAME_LENGTH = 64
MIN_DESCRIPTION_LENGTH = 40
MAX_DESCRIPTION_LENGTH = 1024

VALID_SOURCES = {"original", "third-party"}
VALID_STATUSES = {"active", "reconstructed", "pending"}
VALID_LICENSE_STATUSES = {"verified", "declared", "unknown"}

# SPDX identifiers accepted for original skills (the repository's own work).
ORIGINAL_LICENSES = {
    "MIT",
    "Apache-2.0",
    "BSD-2-Clause",
    "BSD-3-Clause",
    "ISC",
    "MPL-2.0",
    "Unlicense",
    "CC0-1.0",
    "CC-BY-4.0",
}

# SPDX identifiers we recognise for third-party skills. Anything else that looks
# like an SPDX id is allowed with a warning, so new licenses are not blocked.
KNOWN_THIRD_PARTY_LICENSES = ORIGINAL_LICENSES | {
    "0BSD",
    "Zlib",
    "BSL-1.0",
    "Artistic-2.0",
    "CC-BY-SA-4.0",
    "CC-BY-ND-4.0",
    "CC-BY-NC-4.0",
    "CC-BY-NC-SA-4.0",
    "GPL-2.0-only",
    "GPL-3.0-only",
    "LGPL-2.1-only",
    "LGPL-3.0-only",
    "AGPL-3.0-only",
    "MPL-2.0",
    "EPL-2.0",
    "Elastic-2.0",
    "BUSL-1.1",
    # SPDX LicenseRef for MotionSites' split MIT + examples/media terms.
    "LicenseRef-MotionSites",
}

LICENSE_FILE_PREFIXES = ("LICENSE", "LICENCE", "COPYING", "NOTICE")
JUNK_NAMES = {
    "__pycache__",
    ".DS_Store",
    "Thumbs.db",
    ".pytest_cache",
    ".mypy_cache",
    "node_modules",
}

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
CATEGORY_RE = re.compile(r"^[a-z][a-z0-9-]*$")
SPDX_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+-]*$")
FRONTMATTER_KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):(?:\s+(.*))?$")
BUNDLE_TOKEN_RE = re.compile(r"bundles/[a-z0-9-]+/SKILL\.md")
SKILL_TOKEN_RE = re.compile(r"skills/[a-z0-9_-]+/[a-z0-9_-]+/SKILL\.md")


@dataclass(frozen=True)
class Issue:
    """One validation finding."""

    level: str
    code: str
    message: str
    path: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "level": self.level,
            "code": self.code,
            "message": self.message,
            "path": self.path,
        }


@dataclass
class Report:
    """Result of validating a repository."""

    root: str
    strict_licenses: bool = False
    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.errors

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "root": self.root,
            "strict_licenses": self.strict_licenses,
            "errors": [issue.to_dict() for issue in self.errors],
            "warnings": [issue.to_dict() for issue in self.warnings],
            "stats": self.stats,
        }


# ---------------------------------------------------------------------------
# Frontmatter parsing (the small YAML subset used by SKILL.md files)
# ---------------------------------------------------------------------------


def _parse_scalar(value: str) -> str:
    """Parse a single-line YAML scalar: quoted or plain."""
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        inner = value[1:-1]
        return (
            inner.replace('\\"', '"')
            .replace("\\n", "\n")
            .replace("\\t", "\t")
            .replace("\\\\", "\\")
        )
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def _parse_block(header: str, block: list[str]) -> str:
    """Parse a ``>`` (folded) or ``|`` (literal) block scalar."""
    non_empty = [line for line in block if line.strip()]
    if not non_empty:
        return ""
    indent = min(len(line) - len(line.lstrip(" \t")) for line in non_empty)
    cleaned = [line[indent:] if line.strip() else "" for line in block]
    if header.startswith("|"):
        return "\n".join(cleaned).strip()
    # Folded style: single newlines become spaces, blank lines become newlines.
    out = ""
    for line in cleaned:
        if not line.strip():
            out += "\n"
        else:
            if out and not out.endswith("\n"):
                out += " "
            out += line.strip()
    return out.strip()


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """Return the top-level frontmatter keys as strings, or ``None``.

    Supports plain scalars, single/double quoted scalars, folded (``>``,
    ``>-``, ``>+``) and literal (``|``, ``|-``, ``|+``) block scalars, and
    multi-line plain scalars. Nested mappings (for example ``metadata:`` or
    ``hooks:``) are returned as their raw indented text; their contents are not
    validated.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() in {"---", "..."}:
            end = index
            break
    if end is None:
        return None

    block_lines = lines[1:end]
    result: dict[str, str] = {}
    index = 0
    while index < len(block_lines):
        line = block_lines[index]
        if not line.strip() or line.lstrip().startswith("#"):
            index += 1
            continue
        if line[0] in " \t":
            # Indented line without an owning key; ignore.
            index += 1
            continue
        match = FRONTMATTER_KEY_RE.match(line)
        if not match:
            index += 1
            continue
        key = match.group(1)
        rest = (match.group(2) or "").strip()
        index += 1

        continuation: list[str] = []
        while index < len(block_lines):
            nxt = block_lines[index]
            if not nxt.strip():
                continuation.append("")
                index += 1
                continue
            if nxt[0] in " \t":
                continuation.append(nxt)
                index += 1
                continue
            break
        while continuation and not continuation[-1].strip():
            continuation.pop()

        if rest[:1] in {">", "|"}:
            result[key] = _parse_block(rest, continuation)
        elif rest == "":
            result[key] = "\n".join(continuation).strip()
        else:
            value = _parse_scalar(rest)
            if continuation and not rest.startswith(('"', "'")):
                extra = " ".join(line.strip() for line in continuation if line.strip())
                if extra:
                    value = f"{value} {extra}".strip()
            result[key] = value
    return result


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def _non_empty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_repo(root: Path | str, *, strict_licenses: bool = False) -> Report:
    """Validate the repository at ``root`` and return a :class:`Report`."""
    root = Path(root).resolve()
    report = Report(root=str(root), strict_licenses=strict_licenses)
    errors: list[Issue] = []
    warnings: list[Issue] = []

    def err(code: str, message: str, path: str = "") -> None:
        errors.append(Issue("error", code, message, path))

    def warn(code: str, message: str, path: str = "") -> None:
        warnings.append(Issue("warning", code, message, path))

    stats: dict[str, Any] = {
        "categories": 0,
        "bundles": 0,
        "skills": 0,
        "original": 0,
        "third_party": 0,
        "active": 0,
        "reconstructed": 0,
        "pending": 0,
        "licenses_verified": 0,
        "licenses_declared": 0,
        "licenses_unverified": 0,
    }
    report.stats = stats

    # -- Load catalog.json -------------------------------------------------
    catalog_file = root / "catalog.json"
    try:
        catalog_text = catalog_file.read_text(encoding="utf-8")
    except OSError:
        err("catalog-missing", "catalog.json is missing or unreadable", "catalog.json")
        return _finalize(report, errors, warnings, strict_licenses)
    try:
        catalog = json.loads(catalog_text)
    except json.JSONDecodeError as exc:
        err("catalog-json", f"catalog.json is not valid JSON: {exc}", "catalog.json")
        return _finalize(report, errors, warnings, strict_licenses)
    if not isinstance(catalog, dict):
        err("catalog-shape", "catalog.json must contain a JSON object at the top level", "catalog.json")
        return _finalize(report, errors, warnings, strict_licenses)

    schema_version = catalog.get("schema_version")
    if isinstance(schema_version, bool) or schema_version != SCHEMA_VERSION:
        err(
            "schema-version",
            f"catalog.json schema_version must be {SCHEMA_VERSION} (got {schema_version!r})",
            "catalog.json",
        )
    for field_name in ("name", "description"):
        if not _non_empty_str(catalog.get(field_name)):
            err("catalog-field", f"catalog.json is missing a non-empty {field_name!r}", "catalog.json")

    router_rel = catalog.get("router")
    if not _non_empty_str(router_rel):
        err("catalog-field", "catalog.json is missing a non-empty 'router' path", "catalog.json")
        router_rel = "router/SKILL.md"
    assert isinstance(router_rel, str)

    raw_categories = catalog.get("categories")
    raw_skills = catalog.get("skills")
    if not isinstance(raw_categories, list) or not raw_categories:
        err("catalog-shape", "catalog.json must contain a non-empty 'categories' list", "catalog.json")
        raw_categories = []
    if not isinstance(raw_skills, list) or not raw_skills:
        err("catalog-shape", "catalog.json must contain a non-empty 'skills' list", "catalog.json")
        raw_skills = []

    # -- Categories --------------------------------------------------------
    categories: dict[str, dict[str, Any]] = {}
    for index, category in enumerate(raw_categories):
        where = f"catalog.json#categories[{index}]"
        if not isinstance(category, dict):
            err("category-shape", f"{where} must be an object", where)
            continue
        category_id = category.get("id")
        if not isinstance(category_id, str) or not CATEGORY_RE.match(category_id):
            err(
                "category-id",
                f"{where}: id must match {CATEGORY_RE.pattern} (got {category_id!r})",
                where,
            )
            continue
        if category_id in categories:
            err("category-duplicate", f"{where}: duplicate category id {category_id!r}", where)
            continue
        categories[category_id] = category
        for field_name in ("title", "description"):
            if not _non_empty_str(category.get(field_name)):
                err(
                    "category-field",
                    f"category {category_id!r} is missing a non-empty {field_name!r}",
                    where,
                )
    stats["categories"] = len(categories)

    for category_id, category in categories.items():
        expected_bundle = f"bundles/{category_id}/SKILL.md"
        bundle = category.get("bundle")
        if not _non_empty_str(bundle):
            err(
                "category-bundle",
                f"category {category_id!r} is missing a non-empty 'bundle' path",
                f"catalog.json#categories[{category_id}]",
            )
        elif bundle != expected_bundle:
            err(
                "category-bundle-path",
                f"category {category_id!r} bundle must be {expected_bundle!r} (got {bundle!r})",
                f"catalog.json#categories[{category_id}]",
            )

    # -- Skills (catalog metadata) ----------------------------------------
    entries: dict[str, dict[str, Any]] = {}
    by_category: dict[str, list[str]] = {category_id: [] for category_id in categories}

    for index, entry in enumerate(raw_skills):
        where = f"catalog.json#skills[{index}]"
        if not isinstance(entry, dict):
            err("skill-shape", f"{where} must be an object", where)
            continue
        name = entry.get("name")
        if not isinstance(name, str) or not NAME_RE.match(name):
            err(
                "skill-name",
                f"{where}: name must match {NAME_RE.pattern} (got {name!r})",
                where,
            )
            continue
        if len(name) > MAX_NAME_LENGTH:
            err(
                "skill-name",
                f"skill {name!r}: name is {len(name)} characters; the limit is {MAX_NAME_LENGTH}",
                where,
            )
            continue
        if name in entries:
            err("skill-duplicate", f"{where}: duplicate skill name {name!r}", where)
            continue
        entries[name] = entry

        skill_path = f"catalog.json#skills/{name}"
        category = entry.get("category")
        if not isinstance(category, str) or category not in categories:
            err(
                "skill-category",
                f"skill {name!r}: unknown category {category!r}; expected one of {sorted(categories)}",
                skill_path,
            )
        else:
            by_category[category].append(name)
            expected_path = f"skills/{category}/{name}"
            expected_entrypoint = f"{expected_path}/SKILL.md"
            if entry.get("path") != expected_path:
                err(
                    "skill-path",
                    f"skill {name!r}: path must be {expected_path!r} (got {entry.get('path')!r})",
                    skill_path,
                )
            if entry.get("entrypoint") != expected_entrypoint:
                err(
                    "skill-entrypoint",
                    f"skill {name!r}: entrypoint must be {expected_entrypoint!r} (got {entry.get('entrypoint')!r})",
                    skill_path,
                )

        source = entry.get("source")
        if source not in VALID_SOURCES:
            err(
                "skill-source",
                f"skill {name!r}: source must be one of {sorted(VALID_SOURCES)} (got {source!r})",
                skill_path,
            )
        else:
            stats["original" if source == "original" else "third_party"] += 1

        status = entry.get("status")
        if status not in VALID_STATUSES:
            err(
                "skill-status",
                f"skill {name!r}: status must be one of {sorted(VALID_STATUSES)} (got {status!r})",
                skill_path,
            )

        notes = entry.get("notes")
        if notes is not None and (
            not isinstance(notes, list)
            or not notes
            or not all(_non_empty_str(note) for note in notes)
        ):
            err("skill-notes", f"skill {name!r}: notes must be a non-empty list of strings", skill_path)
        if status == "reconstructed" and not notes:
            err(
                "reconstructed-note",
                f"skill {name!r}: status 'reconstructed' requires a note explaining what was reconstructed",
                skill_path,
            )

        # License policy
        license_id = entry.get("license")
        license_status = entry.get("license_status")
        evidence = entry.get("license_evidence")
        if not _non_empty_str(evidence):
            err(
                "license-evidence",
                f"skill {name!r}: license_evidence must be a non-empty string",
                skill_path,
            )
        if license_status not in VALID_LICENSE_STATUSES:
            err(
                "license-status",
                f"skill {name!r}: license_status must be one of {sorted(VALID_LICENSE_STATUSES)} (got {license_status!r})",
                skill_path,
            )
        elif not _non_empty_str(license_id):
            err("license-missing", f"skill {name!r}: license must be a non-empty SPDX id or 'unverified'", skill_path)
        elif license_id == "unverified":
            stats["licenses_unverified"] += 1
            if license_status != "unknown":
                err(
                    "license-status",
                    f"skill {name!r}: license 'unverified' requires license_status 'unknown' (got {license_status!r})",
                    skill_path,
                )
            if source == "original":
                err(
                    "license-original",
                    f"skill {name!r}: original skills must have a verified SPDX license, not 'unverified'",
                    skill_path,
                )
            else:
                warn(
                    "license-unverified",
                    f"skill {name!r}: third-party license is unverified — do not redistribute as MIT; add the license when known",
                    skill_path,
                )
        else:
            if not SPDX_RE.match(license_id):
                err(
                    "license-id",
                    f"skill {name!r}: license {license_id!r} is not a valid SPDX-style identifier",
                    skill_path,
                )
            if license_status == "unknown":
                err(
                    "license-status",
                    f"skill {name!r}: license {license_id!r} requires license_status 'declared' or 'verified'",
                    skill_path,
                )
            elif license_status == "declared":
                stats["licenses_declared"] += 1
                if source == "original":
                    err(
                        "license-original",
                        f"skill {name!r}: original skills must have license_status 'verified' (got 'declared')",
                        skill_path,
                    )
                elif license_id not in KNOWN_THIRD_PARTY_LICENSES:
                    warn(
                        "license-unknown-id",
                        f"skill {name!r}: license {license_id!r} is not in the known license list; double-check the SPDX id",
                        skill_path,
                    )
            elif license_status == "verified":
                stats["licenses_verified"] += 1
                if source == "original":
                    if license_id not in ORIGINAL_LICENSES:
                        err(
                            "license-spdx",
                            f"skill {name!r}: original skills must use an approved license id {sorted(ORIGINAL_LICENSES)} (got {license_id!r})",
                            skill_path,
                        )
                elif license_id not in KNOWN_THIRD_PARTY_LICENSES:
                    warn(
                        "license-unknown-id",
                        f"skill {name!r}: license {license_id!r} is not in the known license list; double-check the SPDX id",
                        skill_path,
                    )

        # Attribution
        attribution = entry.get("attribution")
        if not isinstance(attribution, dict):
            err(
                "attribution",
                f"skill {name!r}: attribution must be an object with 'author' and 'url'",
                skill_path,
            )
        else:
            if not _non_empty_str(attribution.get("author")):
                err("attribution-author", f"skill {name!r}: attribution.author must be a non-empty string", skill_path)
            url = attribution.get("url")
            if url is not None and not (isinstance(url, str) and url.startswith(("http://", "https://"))):
                err(
                    "attribution-url",
                    f"skill {name!r}: attribution.url must be null or an http(s) URL (got {url!r})",
                    skill_path,
                )
            note = attribution.get("note")
            if note is not None and not isinstance(note, str):
                err("attribution-note", f"skill {name!r}: attribution.note must be a string", skill_path)

    stats["skills"] = len(entries)

    # -- Filesystem: skills/<category>/<name>/SKILL.md ---------------------
    skills_root = root / "skills"
    if not skills_root.is_dir():
        err("skills-dir", "skills/ directory is missing", "skills")
    else:
        for child in sorted(skills_root.iterdir()):
            rel = f"skills/{child.name}"
            if child.is_dir():
                if child.name not in categories:
                    err(
                        "unregistered-category-dir",
                        f"{rel} is not a category defined in catalog.json",
                        rel,
                    )
            else:
                err(
                    "stray-file",
                    f"unexpected file {rel}; skills live under skills/<category>/<name>/",
                    rel,
                )

    for category_id in categories:
        category_dir = skills_root / category_id
        if not category_dir.is_dir():
            expected_on_disk = [
                skill_name
                for skill_name in by_category[category_id]
                if entries[skill_name].get("status") != "pending"
            ]
            if expected_on_disk:
                err("missing-category-dir", f"skills/{category_id} does not exist", f"skills/{category_id}")
            continue
        registered = set(by_category[category_id])
        for child in sorted(category_dir.iterdir()):
            rel = f"skills/{category_id}/{child.name}"
            if child.is_file():
                err(
                    "stray-file",
                    f"unexpected file {rel}; skills live under {rel}/SKILL.md",
                    rel,
                )
            elif child.is_dir() and child.name not in registered:
                err(
                    "unregistered-skill-dir",
                    f"{rel} is not registered in catalog.json under category {category_id!r}",
                    rel,
                )

    # -- Per-skill SKILL.md checks ----------------------------------------
    for name, entry in entries.items():
        category = entry.get("category")
        status = entry.get("status")
        if status in {"active", "reconstructed"}:
            stats[status] += 1
        elif status == "pending":
            stats["pending"] += 1
        if not isinstance(category, str) or category not in categories:
            continue
        skill_dir = root / "skills" / category / name
        rel_entry = f"skills/{category}/{name}/SKILL.md"
        if status == "pending":
            continue
        if not skill_dir.is_dir():
            err("skill-dir-missing", f"skill {name!r}: directory skills/{category}/{name} does not exist", rel_entry)
            continue
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            err("skill-md-missing", f"skill {name!r}: {rel_entry} is missing", rel_entry)
            continue
        try:
            text = skill_md.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            err("skill-md-unreadable", f"skill {name!r}: {rel_entry} could not be read as UTF-8: {exc}", rel_entry)
            continue

        frontmatter = parse_frontmatter(text)
        if frontmatter is None:
            err(
                "frontmatter-missing",
                f"skill {name!r}: {rel_entry} must start with a YAML frontmatter block delimited by '---'",
                rel_entry,
            )
            continue
        fm_name = frontmatter.get("name", "").strip()
        if not fm_name:
            err("frontmatter-name", f"skill {name!r}: frontmatter is missing 'name'", rel_entry)
        elif fm_name != name:
            err(
                "frontmatter-name",
                f"skill {name!r}: frontmatter name {fm_name!r} does not match directory name {name!r}",
                rel_entry,
            )
        description = frontmatter.get("description", "").strip()
        if not description:
            err("frontmatter-description", f"skill {name!r}: frontmatter is missing 'description'", rel_entry)
        elif len(description) < MIN_DESCRIPTION_LENGTH:
            err(
                "description-short",
                f"skill {name!r}: description is {len(description)} characters; at least {MIN_DESCRIPTION_LENGTH} are needed to route reliably",
                rel_entry,
            )
        elif len(description) > MAX_DESCRIPTION_LENGTH:
            err(
                "description-long",
                f"skill {name!r}: description is {len(description)} characters; the limit is {MAX_DESCRIPTION_LENGTH}",
                rel_entry,
            )

        if entry.get("license_status") == "verified":
            has_license_file = False
            for child in skill_dir.iterdir():
                if child.is_file() and child.name.upper().startswith(LICENSE_FILE_PREFIXES):
                    has_license_file = True
                    break
            if not has_license_file:
                err(
                    "license-file-missing",
                    f"skill {name!r}: license_status is 'verified' but no LICENSE/LICENSE.md/COPYING/NOTICE file exists in skills/{category}/{name}",
                    f"skills/{category}/{name}",
                )

        for junk in skill_dir.rglob("*"):
            if junk.name in JUNK_NAMES:
                warn(
                    "junk-file",
                    f"skill {name!r}: remove junk path {junk.relative_to(skill_dir).as_posix()}",
                    f"skills/{category}/{name}",
                )
                break

    # -- Reference checks --------------------------------------------------
    def check_tokens(rel: str, text: str) -> None:
        for token in sorted(set(SKILL_TOKEN_RE.findall(text))):
            parts = token.split("/")
            category_id, skill_name = parts[1], parts[2]
            entry = entries.get(skill_name)
            if entry is None or entry.get("category") != category_id:
                err(
                    "dangling-reference",
                    f"{rel} references {token}, which is not a registered skill path",
                    rel,
                )
            elif entry.get("status") != "pending" and not (root / token).is_file():
                err("dangling-reference", f"{rel} references {token}, which does not exist on disk", rel)
        for token in sorted(set(BUNDLE_TOKEN_RE.findall(text))):
            category_id = token.split("/")[1]
            if category_id not in categories:
                err(
                    "dangling-reference",
                    f"{rel} references {token}, which is not a registered bundle",
                    rel,
                )
            elif not (root / token).is_file():
                err("dangling-reference", f"{rel} references {token}, which does not exist on disk", rel)

    # Router
    router_file = root / router_rel
    if not router_file.is_file():
        err("router-missing", f"router {router_rel!r} does not exist", router_rel)
    else:
        try:
            router_text = router_file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            err("router-unreadable", f"router {router_rel!r} could not be read: {exc}", router_rel)
            router_text = ""
        router_frontmatter = parse_frontmatter(router_text)
        if router_frontmatter is None:
            err(
                "router-frontmatter",
                f"{router_rel} must start with a YAML frontmatter block delimited by '---'",
                router_rel,
            )
        else:
            router_name = router_file.parent.name
            if router_frontmatter.get("name", "").strip() != router_name:
                err(
                    "router-name",
                    f"{router_rel}: frontmatter name must be {router_name!r} (got {router_frontmatter.get('name')!r})",
                    router_rel,
                )
            router_description = router_frontmatter.get("description", "").strip()
            if not router_description:
                err("router-description", f"{router_rel}: frontmatter is missing 'description'", router_rel)
            elif not MIN_DESCRIPTION_LENGTH <= len(router_description) <= MAX_DESCRIPTION_LENGTH:
                err(
                    "router-description",
                    f"{router_rel}: description is {len(router_description)} characters; expected {MIN_DESCRIPTION_LENGTH}-{MAX_DESCRIPTION_LENGTH}",
                    router_rel,
                )
        for category_id in categories:
            bundle_rel = f"bundles/{category_id}/SKILL.md"
            if bundle_rel not in router_text:
                err(
                    "router-coverage",
                    f"{router_rel} does not mention {bundle_rel}",
                    router_rel,
                )
        check_tokens(router_rel, router_text)

    # Bundles
    for category_id in categories:
        bundle_rel = f"bundles/{category_id}/SKILL.md"
        bundle_file = root / bundle_rel
        if not bundle_file.is_file():
            err("bundle-missing", f"bundle {bundle_rel!r} does not exist", bundle_rel)
            continue
        stats["bundles"] += 1
        try:
            bundle_text = bundle_file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            err("bundle-unreadable", f"bundle {bundle_rel!r} could not be read: {exc}", bundle_rel)
            continue
        bundle_frontmatter = parse_frontmatter(bundle_text)
        if bundle_frontmatter is None:
            err(
                "bundle-frontmatter",
                f"{bundle_rel} must start with a YAML frontmatter block delimited by '---'",
                bundle_rel,
            )
        else:
            if bundle_frontmatter.get("name", "").strip() != category_id:
                err(
                    "bundle-name",
                    f"{bundle_rel}: frontmatter name must be {category_id!r} (got {bundle_frontmatter.get('name')!r})",
                    bundle_rel,
                )
            bundle_description = bundle_frontmatter.get("description", "").strip()
            if not bundle_description:
                err("bundle-description", f"{bundle_rel}: frontmatter is missing 'description'", bundle_rel)
            elif not MIN_DESCRIPTION_LENGTH <= len(bundle_description) <= MAX_DESCRIPTION_LENGTH:
                err(
                    "bundle-description",
                    f"{bundle_rel}: description is {len(bundle_description)} characters; expected {MIN_DESCRIPTION_LENGTH}-{MAX_DESCRIPTION_LENGTH}",
                    bundle_rel,
                )
        for skill_name in by_category.get(category_id, []):
            if entries[skill_name].get("status") == "pending":
                continue
            target = f"skills/{category_id}/{skill_name}/SKILL.md"
            if target not in bundle_text:
                err(
                    "bundle-coverage",
                    f"{bundle_rel} does not mention {target}",
                    bundle_rel,
                )
        check_tokens(bundle_rel, bundle_text)

    # README
    readme_file = root / "README.md"
    if not readme_file.is_file():
        err("readme-missing", "README.md is missing", "README.md")
    else:
        try:
            readme_text = readme_file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            err("readme-unreadable", f"README.md could not be read: {exc}", "README.md")
            readme_text = ""
        for category_id in categories:
            bundle_rel = f"bundles/{category_id}/SKILL.md"
            if bundle_rel not in readme_text:
                err("readme-coverage", f"README.md does not mention {bundle_rel}", "README.md")
            for skill_name in by_category.get(category_id, []):
                if entries[skill_name].get("status") == "pending":
                    continue
                target = f"skills/{category_id}/{skill_name}/SKILL.md"
                if target not in readme_text:
                    err("readme-coverage", f"README.md does not mention {target}", "README.md")
        check_tokens("README.md", readme_text)

    return _finalize(report, errors, warnings, strict_licenses)


def _finalize(
    report: Report,
    errors: list[Issue],
    warnings: list[Issue],
    strict_licenses: bool,
) -> Report:
    if strict_licenses:
        promoted: list[Issue] = []
        remaining: list[Issue] = []
        for warning in warnings:
            if warning.code == "license-unverified":
                promoted.append(
                    Issue(
                        "error",
                        warning.code,
                        warning.message + " (strict license mode)",
                        warning.path,
                    )
                )
            else:
                remaining.append(warning)
        errors = errors + promoted
        warnings = remaining
    report.errors = errors
    report.warnings = warnings
    return report


# ---------------------------------------------------------------------------
# Command line interface
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="validate_skills.py",
        description=(
            "Validate skillforge: catalog.json, skills/<category>/<name>/SKILL.md layout, "
            "router and bundle coverage, references, and license policy."
        ),
    )
    parser.add_argument(
        "--root",
        metavar="DIR",
        help="repository root to validate (default: the repository containing this script)",
    )
    parser.add_argument(
        "--strict-licenses",
        action="store_true",
        help="treat unverified third-party licenses as errors instead of warnings",
    )
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    return parser


def _print_report(report: Report, stream: Any = None) -> None:
    stream = stream or sys.stdout
    for issue in report.errors:
        print(f"error   [{issue.code}] {issue.message}", file=stream)
    for issue in report.warnings:
        print(f"warning [{issue.code}] {issue.message}", file=stream)
    if report.errors or report.warnings:
        print("", file=stream)
    stats = report.stats
    if report.ok:
        status = "OK" if not report.warnings else "OK (with warnings)"
    else:
        status = "FAILED"
    print(f"skillforge validation: {status}", file=stream)
    if "skills" in stats and "categories" in stats:
        print(
            f"  {stats['skills']} skills in {stats['categories']} categories, {stats['bundles']} bundles",
            file=stream,
        )
        print(
            f"  source: {stats['original']} original, {stats['third_party']} third-party",
            file=stream,
        )
        print(
            f"  status: {stats['active']} active, {stats['reconstructed']} reconstructed, {stats['pending']} pending",
            file=stream,
        )
        strict_note = " (strict license mode)" if report.strict_licenses else ""
        print(
            f"  licenses: {stats['licenses_verified']} verified, {stats['licenses_declared']} declared, "
            f"{stats['licenses_unverified']} unverified{strict_note}",
            file=stream,
        )
    print(
        f"  {len(report.errors)} error(s), {len(report.warnings)} warning(s)",
        file=stream,
    )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path(args.root).resolve() if args.root else REPO_ROOT
    report = validate_repo(root, strict_licenses=args.strict_licenses)
    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        _print_report(report)
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
