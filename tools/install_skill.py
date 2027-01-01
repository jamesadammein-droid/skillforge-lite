"""Copy skill folders from skillforge into an agent skills directory.

Safety rules:

* Only install skills registered as ``active`` or ``reconstructed`` in
  ``catalog.json``; ``pending`` entries are refused.
* Never overwrite an existing target folder unless ``--force`` is passed.
* Third-party skills whose license status is ``unknown`` (``license:
  "unverified"``) are refused unless ``--allow-unverified`` is passed; when
  allowed, a warning is printed reminding you not to redistribute them as MIT.
* Dry-run mode prints what would happen without creating or deleting anything.

Examples::

    python tools/install_skill.py accessibility-audit --dest ~/.agents/skills
    python tools/install_skill.py spec-writing --dest ./skills --dry-run
    python tools/install_skill.py unslop --dest ./skills --allow-unverified
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.catalog_index import CatalogError, load_catalog, resolve_root, skill_directory  # noqa: E402

IGNORED_NAMES = {
    "__pycache__",
    ".DS_Store",
    "Thumbs.db",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="install_skill.py",
        description="Copy one or more skillforge skills into an agent skills directory.",
    )
    parser.add_argument("skills", nargs="+", metavar="NAME", help="skill name(s) from catalog.json")
    parser.add_argument("--dest", required=True, metavar="DIR", help="target skills directory")
    parser.add_argument("--root", metavar="DIR", help="repository root (default: this repository)")
    parser.add_argument("--category", help="require the skill to belong to this category")
    parser.add_argument("--force", action="store_true", help="replace an existing skill folder in --dest")
    parser.add_argument(
        "--allow-unverified",
        action="store_true",
        help="allow installing third-party skills whose license is unverified",
    )
    parser.add_argument("--dry-run", action="store_true", help="print the plan without copying anything")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    return parser


def _ignore_junk(directory: str, names: list[str]) -> set[str]:
    ignored = set()
    for name in names:
        if name in IGNORED_NAMES or name.endswith((".pyc", ".pyo", ".swp", "~")):
            ignored.add(name)
    return ignored


def _count_files(directory: Path) -> int:
    return sum(1 for path in directory.rglob("*") if path.is_file())


def install_skills(
    *,
    names: list[str],
    dest: Path | str,
    root: Path | str | None = None,
    category: str | None = None,
    force: bool = False,
    allow_unverified: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Validate and copy skills; return a result dict with ``installed`` and ``errors``."""
    catalog = load_catalog(root)
    repo_root = resolve_root(root)
    destination_root = Path(dest).expanduser().resolve()
    entries = {
        entry["name"]: entry
        for entry in catalog.get("skills", [])
        if isinstance(entry, dict) and isinstance(entry.get("name"), str)
    }

    errors: list[str] = []
    warnings: list[str] = []
    plans: list[tuple[dict[str, Any], Path, Path]] = []

    seen: set[str] = set()
    for name in names:
        if name in seen:
            errors.append(f"skill {name!r} was requested more than once")
            continue
        seen.add(name)

        entry = entries.get(name)
        if entry is None:
            errors.append(f"unknown skill {name!r}; run 'python tools/find_skill.py --list-skills'")
            continue
        if category is not None and entry.get("category") != category:
            errors.append(
                f"skill {name!r} is in category {entry.get('category')!r}, not {category!r}"
            )
            continue
        if entry.get("status") == "pending":
            errors.append(f"skill {name!r} is pending and has no files on disk yet")
            continue
        if entry.get("status") not in {"active", "reconstructed"}:
            errors.append(f"skill {name!r} has unsupported status {entry.get('status')!r}")
            continue

        source_dir = skill_directory(repo_root, entry)
        if not source_dir.is_dir():
            errors.append(f"skill {name!r}: source directory {source_dir} is missing")
            continue
        if not (source_dir / "SKILL.md").is_file():
            errors.append(f"skill {name!r}: source directory {source_dir} has no SKILL.md")
            continue

        license_status = entry.get("license_status", "unknown")
        license_id = entry.get("license", "unverified")
        if license_status == "unknown" and not allow_unverified:
            errors.append(
                f"skill {name!r} has an unverified third-party license; "
                "pass --allow-unverified to install it anyway (do not redistribute it as MIT)"
            )
            continue
        if license_status == "unknown":
            warnings.append(
                f"skill {name!r}: license is unverified — treat as unverified and do not redistribute as MIT"
            )
        elif license_status == "declared":
            warnings.append(
                f"skill {name!r}: license {license_id} is declared in the skill text but no LICENSE file is bundled"
            )

        target = destination_root / name
        if target.exists():
            if not force:
                errors.append(
                    f"target {target} already exists; pass --force to replace it"
                )
                continue
            if not target.is_dir() or target.is_symlink():
                errors.append(f"target {target} exists and is not a regular directory; refusing to replace it")
                continue
        plans.append((entry, source_dir, target))

    if errors:
        return {
            "ok": False,
            "dry_run": dry_run,
            "dest": str(destination_root),
            "installed": [],
            "warnings": warnings,
            "errors": errors,
        }

    installed: list[dict[str, Any]] = []
    for entry, source_dir, target in plans:
        name = entry["name"]
        file_count = _count_files(source_dir)
        record = {
            "name": name,
            "category": entry.get("category"),
            "source": entry.get("source"),
            "status": entry.get("status"),
            "license": entry.get("license"),
            "license_status": entry.get("license_status"),
            "from": str(source_dir),
            "to": str(target),
            "files": file_count,
        }
        if not dry_run:
            destination_root.mkdir(parents=True, exist_ok=True)
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(source_dir, target, ignore=_ignore_junk)
            record["files"] = _count_files(target)
        installed.append(record)

    return {
        "ok": True,
        "dry_run": dry_run,
        "dest": str(destination_root),
        "installed": installed,
        "warnings": warnings,
        "errors": [],
    }


def run(args: argparse.Namespace) -> int:
    try:
        result = install_skills(
            names=list(args.skills),
            dest=args.dest,
            root=args.root,
            category=args.category,
            force=args.force,
            allow_unverified=args.allow_unverified,
            dry_run=args.dry_run,
        )
    except CatalogError as exc:
        payload = {
            "ok": False,
            "dry_run": args.dry_run,
            "dest": str(Path(args.dest).expanduser()),
            "installed": [],
            "warnings": [],
            "errors": [str(exc)],
        }
        if args.json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["ok"] else 1

    for warning in result["warnings"]:
        print(f"warning: {warning}", file=sys.stderr)
    for error in result["errors"]:
        print(f"error: {error}", file=sys.stderr)
    if result["ok"]:
        verb = "Would install" if result["dry_run"] else "Installed"
        for item in result["installed"]:
            license_note = f"{item['license']} ({item['license_status']})"
            print(
                f"{verb} {item['name']} -> {item['to']} "
                f"({item['files']} file(s), {item['source']}, license {license_note})"
            )
        if result["dry_run"]:
            print("Dry run: nothing was copied.")
    return 0 if result["ok"] else 1


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
