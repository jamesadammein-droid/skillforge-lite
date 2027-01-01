"""Tests for the discovery tools.

Covers ``tools/find_skill.py``, ``tools/install_skill.py``, and
``tools/build_catalog_page.py``. Most tests use small throwaway fixture
repositories; catalog-page tests also check that this repository's checked-in
``docs/catalog.html`` matches what the generator produces.
"""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools import build_catalog_page as bcp  # noqa: E402
from tools import catalog_index as ci  # noqa: E402
from tools import find_skill as fs  # noqa: E402
from tools import install_skill as ins  # noqa: E402


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_skill(path: Path, name: str, description: str) -> None:
    write_text(path, f"---\nname: {name}\ndescription: {description}\n---\n\n# {name}\n")


def invoke(main_func, argv: list[str]) -> tuple[int, str, str]:
    stdout, stderr = io.StringIO(), io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        try:
            code = main_func(argv)
        except SystemExit as exc:  # argparse errors
            code = exc.code if isinstance(exc.code, int) else 1
    return code, stdout.getvalue(), stderr.getvalue()


def build_fixture(root: Path) -> Path:
    catalog = {
        "schema_version": 1,
        "name": "skillforge",
        "title": "Skillforge Fixture",
        "description": "Fixture catalog for discovery tool tests.",
        "router": "router/SKILL.md",
        "categories": [
            {
                "id": "alpha",
                "title": "Alpha",
                "description": "Alpha fixture category.",
                "bundle": "bundles/alpha/SKILL.md",
            }
        ],
        "skills": [
            {
                "name": "orig-skill",
                "category": "alpha",
                "path": "skills/alpha/orig-skill",
                "entrypoint": "skills/alpha/orig-skill/SKILL.md",
                "source": "original",
                "status": "active",
                "license": "MIT",
                "license_status": "verified",
                "license_evidence": "MIT LICENSE file in the skill directory.",
                "attribution": {
                    "author": "jamesadammein-droid (Skillforge)",
                    "url": "https://github.com/jamesadammein-droid/skillforge",
                    "note": "Original fixture skill.",
                },
            },
            {
                "name": "declared-skill",
                "category": "alpha",
                "path": "skills/alpha/declared-skill",
                "entrypoint": "skills/alpha/declared-skill/SKILL.md",
                "source": "third-party",
                "status": "active",
                "license": "MIT",
                "license_status": "declared",
                "license_evidence": "MIT declared in frontmatter.",
                "attribution": {"author": "Fixture Author", "url": None},
            },
            {
                "name": "unknown-skill",
                "category": "alpha",
                "path": "skills/alpha/unknown-skill",
                "entrypoint": "skills/alpha/unknown-skill/SKILL.md",
                "source": "third-party",
                "status": "active",
                "license": "unverified",
                "license_status": "unknown",
                "license_evidence": "No license found.",
                "attribution": {"author": "unverified", "url": None},
            },
            {
                "name": "pending-skill",
                "category": "alpha",
                "path": "skills/alpha/pending-skill",
                "entrypoint": "skills/alpha/pending-skill/SKILL.md",
                "source": "original",
                "status": "pending",
                "license": "MIT",
                "license_status": "verified",
                "license_evidence": "LICENSE file in the skill directory.",
                "attribution": {"author": "Skillforge", "url": None},
            },
        ],
    }
    write_text(root / "catalog.json", json.dumps(catalog, indent=2) + "\n")
    write_skill(
        root / "skills/alpha/orig-skill/SKILL.md",
        "orig-skill",
        "Original fixture skill for testing installs, search, and catalog pages.",
    )
    write_text(
        root / "skills/alpha/orig-skill/LICENSE",
        "MIT License\n\nCopyright (c) 2027 jamesadammein-droid\n",
    )
    write_text(root / "skills/alpha/orig-skill/__pycache__/junk.pyc", "junk")
    write_skill(
        root / "skills/alpha/declared-skill/SKILL.md",
        "declared-skill",
        "Third-party fixture skill that declares MIT in its own frontmatter text.",
    )
    write_skill(
        root / "skills/alpha/unknown-skill/SKILL.md",
        "unknown-skill",
        "Third-party fixture skill whose license status is unknown and unverified.",
    )
    return root


class CatalogIndexTests(unittest.TestCase):
    def test_load_catalog_missing_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ci.CatalogError):
                ci.load_catalog(tmp)

    def test_load_catalog_invalid_json_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_text(Path(tmp) / "catalog.json", "{not json")
            with self.assertRaises(ci.CatalogError):
                ci.load_catalog(tmp)

    def test_load_catalog_rejects_non_object(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_text(Path(tmp) / "catalog.json", "[]")
            with self.assertRaises(ci.CatalogError):
                ci.load_catalog(tmp)

    def test_read_skill_description_handles_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = build_fixture(Path(tmp))
            self.assertEqual(
                ci.read_skill_description(root, {"name": "ghost", "path": "skills/alpha/ghost"}),
                "",
            )
            self.assertEqual(
                ci.read_skill_description(root, {"name": "pending-skill", "path": "skills/alpha/pending-skill"}),
                "",
            )


class FindSkillTests(unittest.TestCase):
    def test_name_search_ranks_matching_skill_first(self) -> None:
        code, out, err = invoke(fs.main, ["accessibility"])
        self.assertEqual(code, 0, err)
        lines = [line for line in out.splitlines() if line.startswith("  ") and "[web-quality]" in line]
        self.assertTrue(lines)
        self.assertIn("accessibility-audit", lines[0])

    def test_searches_skill_description(self) -> None:
        code, out, _ = invoke(fs.main, ["WCAG", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        names = [item["name"] for item in data["results"]]
        self.assertIn("accessibility-audit", names)

    def test_filter_by_category_and_source_json(self) -> None:
        code, out, _ = invoke(fs.main, ["--category", "engineering", "--source", "original", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["count"], 7)
        for item in data["results"]:
            self.assertEqual(item["category"], "engineering")
            self.assertEqual(item["source"], "original")
            self.assertIn("description", item)

    def test_unverified_alias_filters_unknown_licenses(self) -> None:
        code, out, _ = invoke(fs.main, ["--license-status", "unverified", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["results"], [])

    def test_verified_only_includes_all_originals(self) -> None:
        code, out, _ = invoke(fs.main, ["--verified-only", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["count"], 16)
        names = {item["name"] for item in data["results"]}
        self.assertIn("accessibility-audit", names)
        self.assertIn("code-review-checklist", names)
        self.assertTrue(all(item["license_status"] == "verified" for item in data["results"]))

    def test_status_filter_finds_no_reconstructed_skills(self) -> None:
        code, out, _ = invoke(fs.main, ["--status", "reconstructed", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["results"], [])

    def test_filter_without_query_lists_matches(self) -> None:
        code, out, _ = invoke(fs.main, ["--category", "product"])
        self.assertEqual(code, 0)
        self.assertIn("2 skill(s) matching filters", out)
        self.assertIn("spec-writing", out)
        self.assertIn("issue-triage", out)
        self.assertIn("triage", out)

    def test_list_skills_json_counts_all_skills(self) -> None:
        code, out, _ = invoke(fs.main, ["--list-skills", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["count"], 16)
        self.assertEqual(len(data["results"]), 16)
        self.assertNotIn("score", data["results"][0])

    def test_list_categories_json(self) -> None:
        code, out, _ = invoke(fs.main, ["--list-categories", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["count"], 4)
        self.assertEqual(sum(item["skill_count"] for item in data["categories"]), 16)
        ids = [item["id"] for item in data["categories"]]
        self.assertEqual(ids, ["web-quality", "engineering", "writing", "product"])

    def test_list_categories_human_output(self) -> None:
        code, out, _ = invoke(fs.main, ["--list-categories"])
        self.assertEqual(code, 0)
        self.assertIn("4 category/categories", out)
        self.assertIn("bundles/engineering/SKILL.md", out)

    def test_no_arguments_is_a_usage_error(self) -> None:
        code, out, err = invoke(fs.main, [])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("provide a search query", err)

    def test_unknown_query_is_not_an_error(self) -> None:
        code, out, _ = invoke(fs.main, ["zzzznomatch"])
        self.assertEqual(code, 0)
        self.assertIn('0 skill(s) matching "zzzznomatch"', out)
        self.assertIn("Try a broader keyword", out)

    def test_unknown_category_is_a_usage_error(self) -> None:
        code, out, err = invoke(fs.main, ["--category", "nope"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("unknown category", err)

    def test_conflicting_license_flags(self) -> None:
        code, _, err = invoke(fs.main, ["--verified-only", "--license-status", "declared"])
        self.assertEqual(code, 2)
        self.assertIn("conflicts", err)

    def test_missing_catalog_returns_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code, out, err = invoke(fs.main, ["--root", tmp, "anything"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("error:", err)


class InstallSkillTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.root = build_fixture(self.tmp_path / "repo")
        self.dest = self.tmp_path / "dest"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_install(self, *extra: str) -> tuple[int, str, str]:
        return invoke(
            ins.main,
            ["--root", str(self.root), "--dest", str(self.dest), *extra],
        )

    def test_installs_original_with_license_and_skips_junk(self) -> None:
        code, out, err = self.run_install("orig-skill")
        self.assertEqual(code, 0, err)
        self.assertIn("Installed orig-skill", out)
        self.assertIn("MIT (verified)", out)
        self.assertEqual(err, "")
        target = self.dest / "orig-skill"
        self.assertTrue((target / "SKILL.md").is_file())
        self.assertTrue((target / "LICENSE").is_file())
        self.assertFalse((target / "__pycache__").exists())

    def test_blocks_unverified_without_flag(self) -> None:
        code, out, err = self.run_install("unknown-skill")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("--allow-unverified", err)
        self.assertFalse((self.dest / "unknown-skill").exists())

    def test_allows_unverified_with_flag_and_warns(self) -> None:
        code, out, err = self.run_install("unknown-skill", "--allow-unverified")
        self.assertEqual(code, 0, err)
        self.assertIn("Installed unknown-skill", out)
        self.assertIn("unverified", err)
        self.assertTrue((self.dest / "unknown-skill" / "SKILL.md").is_file())

    def test_declared_license_installs_with_notice(self) -> None:
        code, out, err = self.run_install("declared-skill")
        self.assertEqual(code, 0, err)
        self.assertIn("Installed declared-skill", out)
        self.assertIn("declared", err)
        self.assertTrue((self.dest / "declared-skill" / "SKILL.md").is_file())

    def test_refuses_to_overwrite_without_force(self) -> None:
        target = self.dest / "orig-skill"
        write_text(target / "keep.txt", "existing")
        code, out, err = self.run_install("orig-skill")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("already exists", err)
        self.assertTrue((target / "keep.txt").is_file())

    def test_force_replaces_existing_folder(self) -> None:
        target = self.dest / "orig-skill"
        write_text(target / "keep.txt", "existing")
        code, out, err = self.run_install("orig-skill", "--force")
        self.assertEqual(code, 0, err)
        self.assertIn("Installed orig-skill", out)
        self.assertFalse((target / "keep.txt").exists())
        self.assertTrue((target / "SKILL.md").is_file())

    def test_refuses_to_replace_non_directory_even_with_force(self) -> None:
        write_text(self.dest / "orig-skill", "i am a file")
        code, _, err = self.run_install("orig-skill", "--force")
        self.assertEqual(code, 1)
        self.assertIn("not a regular directory", err)
        self.assertEqual((self.dest / "orig-skill").read_text(encoding="utf-8"), "i am a file")

    def test_dry_run_does_not_copy(self) -> None:
        code, out, err = self.run_install("orig-skill", "--dry-run")
        self.assertEqual(code, 0, err)
        self.assertIn("Would install orig-skill", out)
        self.assertIn("Dry run: nothing was copied.", out)
        self.assertFalse(self.dest.exists())

    def test_unknown_skill_installs_nothing(self) -> None:
        code, out, err = self.run_install("orig-skill", "not-a-skill")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("unknown skill", err)
        self.assertFalse(self.dest.exists())

    def test_pending_skill_is_refused(self) -> None:
        code, _, err = self.run_install("pending-skill")
        self.assertEqual(code, 1)
        self.assertIn("pending", err)
        self.assertFalse(self.dest.exists())

    def test_category_mismatch_is_refused(self) -> None:
        code, _, err = self.run_install("orig-skill", "--category", "other")
        self.assertEqual(code, 1)
        self.assertIn("not 'other'", err)
        self.assertFalse(self.dest.exists())

    def test_duplicate_name_is_refused(self) -> None:
        code, _, err = self.run_install("orig-skill", "orig-skill")
        self.assertEqual(code, 1)
        self.assertIn("more than once", err)
        self.assertFalse(self.dest.exists())

    def test_json_output_on_success(self) -> None:
        code, out, err = self.run_install("orig-skill", "--json")
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertTrue(data["ok"])
        self.assertFalse(data["dry_run"])
        self.assertEqual([item["name"] for item in data["installed"]], ["orig-skill"])
        self.assertEqual(data["errors"], [])

    def test_json_output_on_unverified_error(self) -> None:
        code, out, err = self.run_install("unknown-skill", "--json")
        self.assertEqual(code, 1)
        self.assertEqual(err, "")
        data = json.loads(out)
        self.assertFalse(data["ok"])
        self.assertEqual(data["installed"], [])
        self.assertTrue(any("--allow-unverified" in message for message in data["errors"]))

    def test_missing_dest_argument_is_usage_error(self) -> None:
        code, _, err = invoke(ins.main, ["--root", str(self.root), "orig-skill"])
        self.assertEqual(code, 2)
        self.assertIn("--dest", err)


class CatalogPageTests(unittest.TestCase):
    def test_checked_in_catalog_page_is_current(self) -> None:
        code, out, err = invoke(
            bcp.main,
            ["--root", str(REPO_ROOT), "--check"],
        )
        self.assertEqual(code, 0, err)
        self.assertIn("up to date", out)

    def test_real_page_contains_every_skill_entrypoint_and_bundle(self) -> None:
        catalog = ci.load_catalog(REPO_ROOT)
        page = (REPO_ROOT / "docs" / "catalog.html").read_text(encoding="utf-8")
        for entry in catalog["skills"]:
            self.assertIn(entry["entrypoint"], page)
        for category in catalog["categories"]:
            self.assertIn(category["bundle"], page)
            self.assertIn(f'data-category-section="{category["id"]}"', page)

    def test_real_page_is_self_contained(self) -> None:
        page = (REPO_ROOT / "docs" / "catalog.html").read_text(encoding="utf-8")
        for forbidden in ("<link", "<script src", "fetch(", "XMLHttpRequest", "@import", "url(http"):
            self.assertNotIn(forbidden, page)
        self.assertIn('id="search"', page)
        self.assertIn('id="category-filter"', page)
        self.assertIn('id="license-filter"', page)

    def test_build_and_check_on_fixture_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = build_fixture(Path(tmp))
            code, out, err = invoke(bcp.main, ["--root", str(root)])
            self.assertEqual(code, 0, err)
            self.assertIn("wrote", out)
            page_path = root / "docs" / "catalog.html"
            self.assertTrue(page_path.is_file())
            page = page_path.read_text(encoding="utf-8")
            self.assertIn("orig-skill", page)
            self.assertIn("unknown-skill", page)
            self.assertIn("4 skills in 1 categories", page)
            self.assertIn("<strong>2</strong> original MIT", page)
            self.assertIn("<strong>2</strong> third-party", page)
            code, out, err = invoke(bcp.main, ["--root", str(root), "--check"])
            self.assertEqual(code, 0, err)
            self.assertIn("up to date", out)

            page_path.write_text(page + "\n<!-- stale -->\n", encoding="utf-8")
            code, out, err = invoke(bcp.main, ["--root", str(root), "--check"])
            self.assertEqual(code, 1)
            self.assertEqual(out, "")
            self.assertIn("out of date", err)

            page_path.unlink()
            code, _, err = invoke(bcp.main, ["--root", str(root), "--check"])
            self.assertEqual(code, 1)
            self.assertIn("missing", err)

    def test_render_escapes_untrusted_catalog_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = build_fixture(Path(tmp))
            write_skill(
                root / "skills/alpha/orig-skill/SKILL.md",
                "orig-skill",
                'Uses <script>alert("x")</script> & <b>bold</b> in copy.',
            )
            catalog = ci.load_catalog(root)
            for entry in catalog["skills"]:
                if entry["name"] == "orig-skill":
                    entry["attribution"]["note"] = 'note with "quotes" & <img src=x onerror=alert(1)>'
            page = bcp.render_catalog_page(root, catalog)
            self.assertNotIn('<script>alert("x")</script>', page)
            self.assertNotIn("<img src=x onerror=alert(1)>", page)
            self.assertIn("&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;", page)
            self.assertIn("&lt;img src=x onerror=alert(1)&gt;", page)

    def test_output_option_writes_custom_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = build_fixture(Path(tmp))
            target = Path(tmp) / "out" / "page.html"
            code, _, err = invoke(bcp.main, ["--root", str(root), "--output", str(target)])
            self.assertEqual(code, 0, err)
            self.assertTrue(target.is_file())
            self.assertFalse((root / "docs" / "catalog.html").exists())

    def test_missing_catalog_returns_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code, out, err = invoke(bcp.main, ["--root", tmp])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("error:", err)


if __name__ == "__main__":
    unittest.main()
