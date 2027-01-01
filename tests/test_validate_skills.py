"""Tests for tools/validate_skills.py.

Most tests build a small throwaway repository (a fixture) in a temporary
directory, change one thing, and assert that the validator reports the
expected finding. The final test class validates this repository itself.
"""

from __future__ import annotations

import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools import validate_skills as vs  # noqa: E402

DESCRIPTION = "A fixture skill used by the validator tests to check routing and metadata rules."
ROUTER_DESCRIPTION = "Router fixture for validator tests that points at the design bundle file."
BUNDLE_DESCRIPTION = "Design bundle fixture for validator tests that names every member skill file."


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_skill(path: Path, name: str = "alpha", description: str = DESCRIPTION) -> None:
    write_text(path, f"---\nname: {name}\ndescription: {description}\n---\n\n# {name}\n")


def default_catalog() -> dict:
    return {
        "schema_version": 1,
        "name": "skillforge",
        "description": "Fixture catalog for the validator tests.",
        "router": "router/SKILL.md",
        "categories": [
            {
                "id": "design",
                "title": "Design",
                "description": "Design fixtures.",
                "bundle": "bundles/design/SKILL.md",
            }
        ],
        "skills": [
            {
                "name": "alpha",
                "category": "design",
                "path": "skills/design/alpha",
                "entrypoint": "skills/design/alpha/SKILL.md",
                "source": "third-party",
                "status": "active",
                "license": "MIT",
                "license_status": "declared",
                "license_evidence": "license: MIT declared in SKILL.md frontmatter.",
                "attribution": {"author": "Fixture Author", "url": "https://example.com/alpha"},
            },
            {
                "name": "beta",
                "category": "design",
                "path": "skills/design/beta",
                "entrypoint": "skills/design/beta/SKILL.md",
                "source": "original",
                "status": "active",
                "license": "MIT",
                "license_status": "verified",
                "license_evidence": "LICENSE file in the skill directory.",
                "attribution": {"author": "Skillforge", "url": None, "note": "Original fixture skill."},
            },
        ],
    }


def build_fixture(root: Path) -> Path:
    write_text(root / "catalog.json", json.dumps(default_catalog(), indent=2))
    write_skill(root / "skills/design/alpha/SKILL.md", "alpha")
    write_skill(root / "skills/design/beta/SKILL.md", "beta")
    write_text(
        root / "skills/design/beta/LICENSE",
        "MIT License\n\nCopyright (c) 2027 Skillforge contributors\n",
    )
    write_text(
        root / "bundles/design/SKILL.md",
        f"---\nname: design\ndescription: {BUNDLE_DESCRIPTION}\n---\n\n"
        "Open skills/design/alpha/SKILL.md or skills/design/beta/SKILL.md.\n",
    )
    write_text(
        root / "router/SKILL.md",
        f"---\nname: router\ndescription: {ROUTER_DESCRIPTION}\n---\n\n"
        "Open bundles/design/SKILL.md.\n",
    )
    write_text(
        root / "README.md",
        "# Fixture\n\n- bundles/design/SKILL.md\n- skills/design/alpha/SKILL.md\n- skills/design/beta/SKILL.md\n",
    )
    return root


class FixtureTestCase(unittest.TestCase):
    """Base class that writes a valid fixture repository for each test."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = build_fixture(Path(self._tmp.name))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    # -- helpers -----------------------------------------------------------

    def validate(self, **kwargs) -> vs.Report:
        return vs.validate_repo(self.root, **kwargs)

    def read_catalog(self) -> dict:
        return json.loads((self.root / "catalog.json").read_text(encoding="utf-8"))

    def save_catalog(self, catalog: dict) -> None:
        write_text(self.root / "catalog.json", json.dumps(catalog, indent=2))

    @staticmethod
    def entry(catalog: dict, name: str) -> dict:
        for item in catalog["skills"]:
            if item["name"] == name:
                return item
        raise KeyError(name)

    def set_alpha_license(self, license_id: str, license_status: str) -> None:
        catalog = self.read_catalog()
        entry = self.entry(catalog, "alpha")
        entry["license"] = license_id
        entry["license_status"] = license_status
        self.save_catalog(catalog)

    def add_bundle_skill(self, name: str) -> None:
        for rel in ("bundles/design/SKILL.md", "README.md"):
            path = self.root / rel
            path.write_text(
                path.read_text(encoding="utf-8") + f"\nSee skills/design/{name}/SKILL.md.\n",
                encoding="utf-8",
            )

    def add_skill(self, name: str, *, create_files: bool = True, **overrides) -> dict:
        catalog = self.read_catalog()
        entry = {
            "name": name,
            "category": "design",
            "path": f"skills/design/{name}",
            "entrypoint": f"skills/design/{name}/SKILL.md",
            "source": "third-party",
            "status": "active",
            "license": "MIT",
            "license_status": "declared",
            "license_evidence": "license: MIT declared in SKILL.md frontmatter.",
            "attribution": {"author": "Fixture Author", "url": "https://example.com/" + name},
        }
        frontmatter_name = overrides.pop("frontmatter_name", name)
        description = overrides.pop("description", DESCRIPTION)
        entry.update(overrides)
        catalog["skills"].append(entry)
        self.save_catalog(catalog)
        if create_files:
            write_skill(self.root / "skills/design" / name / "SKILL.md", frontmatter_name, description)
        if entry.get("status") != "pending":
            self.add_bundle_skill(name)
        return entry

    # -- assertions --------------------------------------------------------

    def assertHasIssue(self, issues: list, code: str) -> None:
        codes = [issue.code for issue in issues]
        self.assertIn(code, codes, f"expected {code!r} in {codes}")

    def assertNoIssue(self, issues: list, code: str) -> None:
        codes = [issue.code for issue in issues]
        self.assertNotIn(code, codes, f"unexpected {code!r} in {codes}")

    def assertError(self, report: vs.Report, code: str) -> None:
        self.assertHasIssue(report.errors, code)
        self.assertFalse(report.ok)

    def assertWarning(self, report: vs.Report, code: str) -> None:
        self.assertHasIssue(report.warnings, code)


class FrontmatterTests(unittest.TestCase):
    def test_plain_scalars(self) -> None:
        fm = vs.parse_frontmatter("---\nname: alpha\ndescription: Does a useful thing\n---\nBody\n")
        self.assertEqual(fm, {"name": "alpha", "description": "Does a useful thing"})

    def test_double_quoted_scalar_with_escapes(self) -> None:
        fm = vs.parse_frontmatter('---\ndescription: "Say \\"hi\\"\\nNow"\n---\n')
        self.assertEqual(fm["description"], 'Say "hi"\nNow')

    def test_single_quoted_scalar_with_doubled_apostrophe(self) -> None:
        fm = vs.parse_frontmatter("---\ndescription: 'It''s fine'\n---\n")
        self.assertEqual(fm["description"], "It's fine")

    def test_folded_block_scalar(self) -> None:
        text = (
            "---\nname: alpha\ndescription: >-\n  First line\n  second line\n\n"
            "  New paragraph\nother: kept\n---\n"
        )
        fm = vs.parse_frontmatter(text)
        self.assertEqual(fm["name"], "alpha")
        self.assertEqual(fm["description"], "First line second line\nNew paragraph")
        self.assertEqual(fm["other"], "kept")

    def test_literal_block_scalar(self) -> None:
        fm = vs.parse_frontmatter("---\ndescription: |\n  line one\n  line two\n---\n")
        self.assertEqual(fm["description"], "line one\nline two")

    def test_multiline_plain_scalar(self) -> None:
        fm = vs.parse_frontmatter("---\ndescription: first line\n  second line\nname: alpha\n---\n")
        self.assertEqual(fm["description"], "first line second line")
        self.assertEqual(fm["name"], "alpha")

    def test_nested_mapping_keeps_raw_text_and_later_keys(self) -> None:
        text = (
            "---\nname: alpha\nhooks:\n  Stop:\n    - command: node gate.mjs\n"
            "metadata:\n  author: someone\ndescription: kept\n---\n"
        )
        fm = vs.parse_frontmatter(text)
        self.assertEqual(fm["name"], "alpha")
        self.assertIn("Stop:", fm["hooks"])
        self.assertIn("- command: node gate.mjs", fm["hooks"])
        self.assertIn("author: someone", fm["metadata"])
        self.assertEqual(fm["description"], "kept")

    def test_missing_frontmatter_returns_none(self) -> None:
        self.assertIsNone(vs.parse_frontmatter("# Just a heading\n"))
        self.assertIsNone(vs.parse_frontmatter(""))

    def test_unterminated_frontmatter_returns_none(self) -> None:
        self.assertIsNone(vs.parse_frontmatter("---\nname: alpha\ndescription: never closed\n"))

    def test_crlf_line_endings(self) -> None:
        fm = vs.parse_frontmatter("---\r\nname: alpha\r\ndescription: >-\r\n  folded line\r\n---\r\n")
        self.assertEqual(fm["name"], "alpha")
        self.assertEqual(fm["description"], "folded line")

    def test_value_containing_colon(self) -> None:
        fm = vs.parse_frontmatter("---\ndescription: Use when: the user asks\n---\n")
        self.assertEqual(fm["description"], "Use when: the user asks")

    def test_empty_frontmatter_block_returns_empty_dict(self) -> None:
        self.assertEqual(vs.parse_frontmatter("---\n---\nBody\n"), {})


class ValidFixtureTests(FixtureTestCase):
    def test_valid_fixture_has_no_errors_or_warnings(self) -> None:
        report = self.validate()
        self.assertTrue(report.ok)
        self.assertEqual(report.errors, [])
        self.assertEqual(report.warnings, [])
        self.assertFalse(report.strict_licenses)

    def test_valid_fixture_stats(self) -> None:
        report = self.validate()
        self.assertEqual(
            report.stats,
            {
                "categories": 1,
                "bundles": 1,
                "skills": 2,
                "original": 1,
                "third_party": 1,
                "active": 2,
                "reconstructed": 0,
                "pending": 0,
                "licenses_verified": 1,
                "licenses_declared": 1,
                "licenses_unverified": 0,
            },
        )

    def test_accepts_string_root_and_resolves_path(self) -> None:
        report = vs.validate_repo(str(self.root))
        self.assertTrue(report.ok)
        self.assertEqual(report.root, str(self.root.resolve()))

    def test_issue_to_dict(self) -> None:
        issue = vs.Issue("error", "code-x", "message", "some/path")
        self.assertEqual(
            issue.to_dict(),
            {"level": "error", "code": "code-x", "message": "message", "path": "some/path"},
        )

    def test_report_to_dict_shape(self) -> None:
        report = self.validate(strict_licenses=True)
        data = report.to_dict()
        self.assertEqual(set(data), {"ok", "root", "strict_licenses", "errors", "warnings", "stats"})
        self.assertTrue(data["ok"])
        self.assertTrue(data["strict_licenses"])


class CatalogTests(FixtureTestCase):
    def test_missing_catalog(self) -> None:
        (self.root / "catalog.json").unlink()
        self.assertError(self.validate(), "catalog-missing")

    def test_invalid_json(self) -> None:
        write_text(self.root / "catalog.json", "{not json")
        self.assertError(self.validate(), "catalog-json")

    def test_top_level_must_be_object(self) -> None:
        write_text(self.root / "catalog.json", "[]")
        self.assertError(self.validate(), "catalog-shape")

    def test_schema_version_must_be_one(self) -> None:
        catalog = self.read_catalog()
        catalog["schema_version"] = 2
        self.save_catalog(catalog)
        self.assertError(self.validate(), "schema-version")

    def test_schema_version_boolean_is_rejected(self) -> None:
        catalog = self.read_catalog()
        catalog["schema_version"] = True
        self.save_catalog(catalog)
        self.assertError(self.validate(), "schema-version")

    def test_missing_name_and_description(self) -> None:
        catalog = self.read_catalog()
        del catalog["name"]
        del catalog["description"]
        self.save_catalog(catalog)
        report = self.validate()
        self.assertError(report, "catalog-field")
        self.assertEqual(sum(1 for i in report.errors if i.code == "catalog-field"), 2)

    def test_missing_router_path(self) -> None:
        catalog = self.read_catalog()
        del catalog["router"]
        self.save_catalog(catalog)
        report = self.validate()
        self.assertError(report, "catalog-field")
        self.assertEqual([i.code for i in report.errors], ["catalog-field"])

    def test_categories_must_be_non_empty_list(self) -> None:
        catalog = self.read_catalog()
        catalog["categories"] = []
        self.save_catalog(catalog)
        self.assertError(self.validate(), "catalog-shape")

    def test_skills_must_be_non_empty_list(self) -> None:
        catalog = self.read_catalog()
        catalog["skills"] = {}
        self.save_catalog(catalog)
        self.assertError(self.validate(), "catalog-shape")

    def test_category_must_be_object(self) -> None:
        catalog = self.read_catalog()
        catalog["categories"].append("design")
        self.save_catalog(catalog)
        self.assertError(self.validate(), "category-shape")

    def test_invalid_category_id(self) -> None:
        catalog = self.read_catalog()
        catalog["categories"][0]["id"] = "Design"
        self.save_catalog(catalog)
        self.assertError(self.validate(), "category-id")

    def test_duplicate_category_id(self) -> None:
        catalog = self.read_catalog()
        catalog["categories"].append(dict(catalog["categories"][0]))
        self.save_catalog(catalog)
        self.assertError(self.validate(), "category-duplicate")

    def test_category_requires_title_and_description(self) -> None:
        catalog = self.read_catalog()
        catalog["categories"][0]["title"] = ""
        del catalog["categories"][0]["description"]
        self.save_catalog(catalog)
        report = self.validate()
        self.assertEqual(sum(1 for i in report.errors if i.code == "category-field"), 2)

    def test_category_bundle_path_must_follow_convention(self) -> None:
        catalog = self.read_catalog()
        catalog["categories"][0]["bundle"] = "bundles/styling/SKILL.md"
        self.save_catalog(catalog)
        self.assertError(self.validate(), "category-bundle-path")

    def test_category_bundle_is_required(self) -> None:
        catalog = self.read_catalog()
        catalog["categories"][0]["bundle"] = ""
        self.save_catalog(catalog)
        self.assertError(self.validate(), "category-bundle")


class SkillEntryTests(FixtureTestCase):
    def test_skill_must_be_object(self) -> None:
        catalog = self.read_catalog()
        catalog["skills"].append("gamma")
        self.save_catalog(catalog)
        self.assertError(self.validate(), "skill-shape")

    def test_invalid_skill_name(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["name"] = "Alpha Skill"
        self.save_catalog(catalog)
        self.assertError(self.validate(), "skill-name")

    def test_skill_name_length_limit(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["name"] = "a" * (vs.MAX_NAME_LENGTH + 1)
        self.save_catalog(catalog)
        self.assertError(self.validate(), "skill-name")

    def test_duplicate_skill_name(self) -> None:
        catalog = self.read_catalog()
        catalog["skills"].append(dict(self.entry(catalog, "alpha")))
        self.save_catalog(catalog)
        self.assertError(self.validate(), "skill-duplicate")

    def test_unknown_category(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["category"] = "product"
        self.save_catalog(catalog)
        self.assertError(self.validate(), "skill-category")

    def test_path_must_match_category_and_name(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["path"] = "skills/design/other"
        self.save_catalog(catalog)
        report = self.validate()
        self.assertError(report, "skill-path")
        self.assertNoIssue(report.errors, "skill-entrypoint")

    def test_entrypoint_must_match_path(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["entrypoint"] = "skills/design/alpha/README.md"
        self.save_catalog(catalog)
        self.assertError(self.validate(), "skill-entrypoint")

    def test_invalid_source(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["source"] = "imported"
        self.save_catalog(catalog)
        self.assertError(self.validate(), "skill-source")

    def test_invalid_status(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["status"] = "draft"
        self.save_catalog(catalog)
        self.assertError(self.validate(), "skill-status")

    def test_notes_must_be_non_empty_strings(self) -> None:
        for bad_notes in ("a note", [], [""], ["ok", 3]):
            with self.subTest(notes=bad_notes):
                catalog = self.read_catalog()
                self.entry(catalog, "alpha")["notes"] = bad_notes
                self.save_catalog(catalog)
                self.assertError(self.validate(), "skill-notes")

    def test_valid_notes_are_accepted(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["notes"] = ["A caveat worth recording."]
        self.save_catalog(catalog)
        report = self.validate()
        self.assertEqual(report.errors, [])

    def test_reconstructed_requires_notes(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["status"] = "reconstructed"
        self.save_catalog(catalog)
        report = self.validate()
        self.assertError(report, "reconstructed-note")
        self.assertEqual(report.stats["reconstructed"], 1)

    def test_reconstructed_with_notes_is_valid(self) -> None:
        catalog = self.read_catalog()
        entry = self.entry(catalog, "alpha")
        entry["status"] = "reconstructed"
        entry["notes"] = ["Reconstructed from the bundled script."]
        self.save_catalog(catalog)
        report = self.validate()
        self.assertEqual(report.errors, [])
        self.assertEqual(report.stats["reconstructed"], 1)
        self.assertEqual(report.stats["active"], 1)

    def test_attribution_is_required(self) -> None:
        catalog = self.read_catalog()
        del self.entry(catalog, "alpha")["attribution"]
        self.save_catalog(catalog)
        self.assertError(self.validate(), "attribution")

    def test_attribution_author_is_required(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["attribution"]["author"] = "  "
        self.save_catalog(catalog)
        self.assertError(self.validate(), "attribution-author")

    def test_attribution_url_must_be_http_or_null(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["attribution"]["url"] = "ftp://example.com"
        self.save_catalog(catalog)
        self.assertError(self.validate(), "attribution-url")

    def test_attribution_note_must_be_string(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["attribution"]["note"] = 42
        self.save_catalog(catalog)
        self.assertError(self.validate(), "attribution-note")

    def test_attribution_note_is_optional(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "beta")["attribution"].pop("note")
        self.save_catalog(catalog)
        report = self.validate()
        self.assertEqual(report.errors, [])


class FilesystemTests(FixtureTestCase):
    def test_missing_skills_directory(self) -> None:
        shutil.rmtree(self.root / "skills")
        self.assertError(self.validate(), "skills-dir")

    def test_missing_skill_directory(self) -> None:
        shutil.rmtree(self.root / "skills/design/alpha")
        self.assertError(self.validate(), "skill-dir-missing")

    def test_missing_skill_md(self) -> None:
        (self.root / "skills/design/alpha/SKILL.md").unlink()
        self.assertError(self.validate(), "skill-md-missing")

    def test_unregistered_skill_directory(self) -> None:
        write_skill(self.root / "skills/design/gamma/SKILL.md", "gamma")
        report = self.validate()
        self.assertError(report, "unregistered-skill-dir")
        self.assertIn("gamma", next(i.message for i in report.errors if i.code == "unregistered-skill-dir"))

    def test_unregistered_category_directory(self) -> None:
        write_skill(self.root / "skills/motion/alpha/SKILL.md", "alpha")
        self.assertError(self.validate(), "unregistered-category-dir")

    def test_stray_file_in_category_directory(self) -> None:
        write_text(self.root / "skills/design/notes.txt", "stray")
        self.assertError(self.validate(), "stray-file")

    def test_stray_file_in_skills_root(self) -> None:
        write_text(self.root / "skills/README.md", "stray")
        self.assertError(self.validate(), "stray-file")

    def test_pending_skill_needs_no_files_or_mentions(self) -> None:
        self.add_skill("gamma", create_files=False, status="pending")
        report = self.validate()
        self.assertEqual(report.errors, [])
        self.assertEqual(report.warnings, [])
        self.assertTrue(report.ok)
        self.assertEqual(report.stats["pending"], 1)
        self.assertEqual(report.stats["skills"], 3)

    def test_pending_skill_still_needs_a_known_category(self) -> None:
        self.add_skill("gamma", create_files=False, status="pending", category="product")
        self.assertError(self.validate(), "skill-category")

    def test_junk_directory_is_a_warning_not_an_error(self) -> None:
        write_text(self.root / "skills/design/alpha/__pycache__/module.cpython-312.pyc", "junk")
        report = self.validate()
        self.assertTrue(report.ok)
        self.assertEqual([i.code for i in report.warnings], ["junk-file"])

    def test_junk_file_is_a_warning_not_an_error(self) -> None:
        write_text(self.root / "skills/design/alpha/.DS_Store", "junk")
        report = self.validate()
        self.assertTrue(report.ok)
        self.assertEqual([i.code for i in report.warnings], ["junk-file"])

    def test_skill_without_frontmatter(self) -> None:
        write_text(self.root / "skills/design/alpha/SKILL.md", "# Alpha\n")
        self.assertError(self.validate(), "frontmatter-missing")

    def test_frontmatter_name_must_match_directory(self) -> None:
        write_skill(self.root / "skills/design/alpha/SKILL.md", "other")
        self.assertError(self.validate(), "frontmatter-name")

    def test_frontmatter_name_is_required(self) -> None:
        write_text(self.root / "skills/design/alpha/SKILL.md", f"---\ndescription: {DESCRIPTION}\n---\n")
        report = self.validate()
        self.assertError(report, "frontmatter-name")
        self.assertIn("missing 'name'", next(i.message for i in report.errors if i.code == "frontmatter-name"))

    def test_frontmatter_description_is_required(self) -> None:
        write_text(self.root / "skills/design/alpha/SKILL.md", "---\nname: alpha\n---\n")
        self.assertError(self.validate(), "frontmatter-description")

    def test_short_description_is_rejected(self) -> None:
        write_skill(self.root / "skills/design/alpha/SKILL.md", description="Too short.")
        self.assertError(self.validate(), "description-short")

    def test_long_description_is_rejected(self) -> None:
        write_skill(
            self.root / "skills/design/alpha/SKILL.md",
            description="x" * (vs.MAX_DESCRIPTION_LENGTH + 1),
        )
        self.assertError(self.validate(), "description-long")

    def test_description_boundaries_are_accepted(self) -> None:
        for length in (vs.MIN_DESCRIPTION_LENGTH, vs.MAX_DESCRIPTION_LENGTH):
            with self.subTest(length=length):
                write_skill(self.root / "skills/design/alpha/SKILL.md", description="d" * length)
                report = self.validate()
                self.assertEqual(report.errors, [])


class LicensePolicyTests(FixtureTestCase):
    def test_third_party_unverified_license_is_a_warning(self) -> None:
        self.set_alpha_license("unverified", "unknown")
        report = self.validate()
        self.assertTrue(report.ok)
        self.assertEqual(report.errors, [])
        self.assertEqual([i.code for i in report.warnings], ["license-unverified"])
        self.assertEqual(report.warnings[0].level, "warning")
        self.assertEqual(report.stats["licenses_unverified"], 1)
        self.assertEqual(report.stats["licenses_declared"], 0)

    def test_strict_licenses_promotes_unverified_warning(self) -> None:
        self.set_alpha_license("unverified", "unknown")
        report = self.validate(strict_licenses=True)
        self.assertFalse(report.ok)
        self.assertEqual(report.warnings, [])
        self.assertEqual([i.code for i in report.errors], ["license-unverified"])
        self.assertEqual(report.errors[0].level, "error")
        self.assertTrue(report.errors[0].message.endswith("(strict license mode)"))
        self.assertEqual(report.errors[0].path, "catalog.json#skills/alpha")

    def test_strict_licenses_does_not_promote_other_warnings(self) -> None:
        self.set_alpha_license("Custom-1.0", "declared")
        report = self.validate(strict_licenses=True)
        self.assertTrue(report.ok)
        self.assertEqual([i.code for i in report.warnings], ["license-unknown-id"])

    def test_original_skill_cannot_have_declared_license(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "beta")["license_status"] = "declared"
        self.save_catalog(catalog)
        report = self.validate()
        self.assertError(report, "license-original")
        self.assertEqual(report.stats["licenses_declared"], 2)

    def test_original_skill_cannot_be_unverified(self) -> None:
        catalog = self.read_catalog()
        entry = self.entry(catalog, "beta")
        entry["license"] = "unverified"
        entry["license_status"] = "unknown"
        self.save_catalog(catalog)
        report = self.validate()
        self.assertError(report, "license-original")
        self.assertNoIssue(report.warnings, "license-unverified")
        self.assertEqual(report.stats["licenses_unverified"], 1)

    def test_original_skill_requires_approved_spdx_id(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "beta")["license"] = "GPL-3.0-only"
        self.save_catalog(catalog)
        self.assertError(self.validate(), "license-spdx")

    def test_verified_license_requires_license_file(self) -> None:
        (self.root / "skills/design/beta/LICENSE").unlink()
        report = self.validate()
        self.assertError(report, "license-file-missing")

    def test_copying_file_also_counts_as_license_evidence(self) -> None:
        (self.root / "skills/design/beta/LICENSE").unlink()
        write_text(self.root / "skills/design/beta/COPYING", "MIT License text\n")
        report = self.validate()
        self.assertEqual(report.errors, [])

    def test_license_status_must_be_a_known_value(self) -> None:
        self.set_alpha_license("MIT", "assumed")
        self.assertError(self.validate(), "license-status")

    def test_spdx_license_cannot_have_unknown_status(self) -> None:
        self.set_alpha_license("MIT", "unknown")
        self.assertError(self.validate(), "license-status")

    def test_unverified_license_requires_unknown_status(self) -> None:
        self.set_alpha_license("unverified", "declared")
        report = self.validate()
        self.assertError(report, "license-status")
        self.assertNoIssue(report.errors, "license-original")
        self.assertWarning(report, "license-unverified")

    def test_license_id_must_be_non_empty(self) -> None:
        self.set_alpha_license("", "declared")
        self.assertError(self.validate(), "license-missing")

    def test_license_id_must_look_like_spdx(self) -> None:
        self.set_alpha_license("MIT License", "declared")
        self.assertError(self.validate(), "license-id")

    def test_license_evidence_is_required(self) -> None:
        catalog = self.read_catalog()
        self.entry(catalog, "alpha")["license_evidence"] = "  "
        self.save_catalog(catalog)
        self.assertError(self.validate(), "license-evidence")

    def test_unknown_third_party_spdx_id_is_a_warning(self) -> None:
        self.set_alpha_license("Custom-1.0", "declared")
        report = self.validate()
        self.assertTrue(report.ok)
        self.assertEqual([i.code for i in report.warnings], ["license-unknown-id"])

    def test_unknown_third_party_verified_id_is_a_warning(self) -> None:
        self.set_alpha_license("Custom-1.0", "verified")
        write_text(self.root / "skills/design/alpha/LICENSE", "Custom license text\n")
        report = self.validate()
        self.assertTrue(report.ok)
        self.assertEqual([i.code for i in report.warnings], ["license-unknown-id"])
        self.assertEqual(report.stats["licenses_verified"], 2)


class RouterAndBundleTests(FixtureTestCase):
    def test_missing_router(self) -> None:
        (self.root / "router/SKILL.md").unlink()
        self.assertError(self.validate(), "router-missing")

    def test_router_requires_frontmatter(self) -> None:
        write_text(self.root / "router/SKILL.md", "# Router\n\nSee bundles/design/SKILL.md.\n")
        self.assertError(self.validate(), "router-frontmatter")

    def test_router_frontmatter_name_must_be_router(self) -> None:
        write_text(
            self.root / "router/SKILL.md",
            f"---\nname: index\ndescription: {ROUTER_DESCRIPTION}\n---\n\nSee bundles/design/SKILL.md.\n",
        )
        self.assertError(self.validate(), "router-name")

    def test_router_requires_description(self) -> None:
        write_text(self.root / "router/SKILL.md", "---\nname: router\n---\n\nSee bundles/design/SKILL.md.\n")
        self.assertError(self.validate(), "router-description")

    def test_router_description_length_is_checked(self) -> None:
        write_text(
            self.root / "router/SKILL.md",
            "---\nname: router\ndescription: Too short.\n---\n\nSee bundles/design/SKILL.md.\n",
        )
        self.assertError(self.validate(), "router-description")

    def test_router_must_mention_every_bundle(self) -> None:
        write_text(
            self.root / "router/SKILL.md",
            f"---\nname: router\ndescription: {ROUTER_DESCRIPTION}\n---\n\nNo bundle paths here.\n",
        )
        report = self.validate()
        self.assertError(report, "router-coverage")
        self.assertIn("bundles/design/SKILL.md", next(i.message for i in report.errors if i.code == "router-coverage"))
        self.assertNoIssue(report.errors, "dangling-reference")

    def test_router_dangling_skill_reference(self) -> None:
        path = self.root / "router/SKILL.md"
        write_text(path, path.read_text(encoding="utf-8") + "\nAlso see skills/design/ghost/SKILL.md.\n")
        report = self.validate()
        self.assertError(report, "dangling-reference")
        message = next(i.message for i in report.errors if i.code == "dangling-reference")
        self.assertIn("skills/design/ghost/SKILL.md", message)

    def test_skill_reference_with_wrong_category_is_dangling(self) -> None:
        path = self.root / "router/SKILL.md"
        write_text(path, path.read_text(encoding="utf-8") + "\nAlso see skills/motion/alpha/SKILL.md.\n")
        self.assertError(self.validate(), "dangling-reference")

    def test_router_reference_to_missing_bundle(self) -> None:
        path = self.root / "router/SKILL.md"
        write_text(path, path.read_text(encoding="utf-8") + "\nAlso see bundles/styling/SKILL.md.\n")
        self.assertError(self.validate(), "dangling-reference")

    def test_missing_bundle(self) -> None:
        (self.root / "bundles/design/SKILL.md").unlink()
        report = self.validate()
        self.assertError(report, "bundle-missing")
        self.assertEqual(report.stats["bundles"], 0)

    def test_bundle_requires_frontmatter(self) -> None:
        write_text(
            self.root / "bundles/design/SKILL.md",
            "# Design\n\nskills/design/alpha/SKILL.md skills/design/beta/SKILL.md\n",
        )
        self.assertError(self.validate(), "bundle-frontmatter")

    def test_bundle_frontmatter_name_must_match_category(self) -> None:
        write_text(
            self.root / "bundles/design/SKILL.md",
            f"---\nname: styling\ndescription: {BUNDLE_DESCRIPTION}\n---\n\n"
            "skills/design/alpha/SKILL.md skills/design/beta/SKILL.md\n",
        )
        self.assertError(self.validate(), "bundle-name")

    def test_bundle_requires_description(self) -> None:
        write_text(
            self.root / "bundles/design/SKILL.md",
            "---\nname: design\n---\n\nskills/design/alpha/SKILL.md skills/design/beta/SKILL.md\n",
        )
        self.assertError(self.validate(), "bundle-description")

    def test_bundle_description_length_is_checked(self) -> None:
        write_text(
            self.root / "bundles/design/SKILL.md",
            "---\nname: design\ndescription: Short.\n---\n\n"
            "skills/design/alpha/SKILL.md skills/design/beta/SKILL.md\n",
        )
        self.assertError(self.validate(), "bundle-description")

    def test_bundle_must_mention_every_skill(self) -> None:
        write_text(
            self.root / "bundles/design/SKILL.md",
            f"---\nname: design\ndescription: {BUNDLE_DESCRIPTION}\n---\n\n"
            "Only skills/design/alpha/SKILL.md here.\n",
        )
        report = self.validate()
        self.assertError(report, "bundle-coverage")
        self.assertEqual(sum(1 for i in report.errors if i.code == "bundle-coverage"), 1)
        message = next(i.message for i in report.errors if i.code == "bundle-coverage")
        self.assertIn("skills/design/beta/SKILL.md", message)

    def test_bundle_dangling_skill_reference(self) -> None:
        path = self.root / "bundles/design/SKILL.md"
        write_text(path, path.read_text(encoding="utf-8") + "\nAlso see skills/design/ghost/SKILL.md.\n")
        self.assertError(self.validate(), "dangling-reference")

    def test_bundle_dangling_bundle_reference(self) -> None:
        path = self.root / "bundles/design/SKILL.md"
        write_text(path, path.read_text(encoding="utf-8") + "\nSee bundles/ghost/SKILL.md.\n")
        self.assertError(self.validate(), "dangling-reference")

    def test_pending_skill_is_not_required_in_bundle_or_readme(self) -> None:
        self.add_skill("gamma", create_files=False, status="pending")
        report = self.validate()
        self.assertNoIssue(report.errors, "bundle-coverage")
        self.assertNoIssue(report.errors, "readme-coverage")


class ReadmeTests(FixtureTestCase):
    def test_missing_readme(self) -> None:
        (self.root / "README.md").unlink()
        self.assertError(self.validate(), "readme-missing")

    def test_readme_must_mention_every_bundle(self) -> None:
        write_text(
            self.root / "README.md",
            "# Fixture\n\n- skills/design/alpha/SKILL.md\n- skills/design/beta/SKILL.md\n",
        )
        report = self.validate()
        self.assertError(report, "readme-coverage")
        message = next(i.message for i in report.errors if i.code == "readme-coverage")
        self.assertIn("bundles/design/SKILL.md", message)

    def test_readme_must_mention_every_skill(self) -> None:
        write_text(
            self.root / "README.md",
            "# Fixture\n\n- bundles/design/SKILL.md\n- skills/design/beta/SKILL.md\n",
        )
        report = self.validate()
        self.assertError(report, "readme-coverage")
        message = next(i.message for i in report.errors if i.code == "readme-coverage")
        self.assertIn("skills/design/alpha/SKILL.md", message)

    def test_readme_dangling_skill_reference(self) -> None:
        path = self.root / "README.md"
        write_text(path, path.read_text(encoding="utf-8") + "\n- skills/design/ghost/SKILL.md\n")
        self.assertError(self.validate(), "dangling-reference")

    def test_readme_dangling_bundle_reference(self) -> None:
        path = self.root / "README.md"
        write_text(path, path.read_text(encoding="utf-8") + "\n- bundles/ghost/SKILL.md\n")
        self.assertError(self.validate(), "dangling-reference")


class CliTests(FixtureTestCase):
    def run_main(self, *args: str) -> tuple[int, str]:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = vs.main([*args, "--root", str(self.root)])
        return code, buffer.getvalue()

    def test_human_output_and_exit_zero(self) -> None:
        code, output = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("skillforge validation: OK", output)
        self.assertIn("2 skills in 1 categories, 1 bundles", output)
        self.assertIn("0 error(s), 0 warning(s)", output)

    def test_json_output(self) -> None:
        code, output = self.run_main("--json")
        self.assertEqual(code, 0)
        data = json.loads(output)
        self.assertTrue(data["ok"])
        self.assertEqual(data["errors"], [])
        self.assertEqual(data["warnings"], [])
        self.assertEqual(data["stats"]["skills"], 2)
        self.assertFalse(data["strict_licenses"])

    def test_warning_only_run_exits_zero(self) -> None:
        self.set_alpha_license("unverified", "unknown")
        code, output = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("skillforge validation: OK (with warnings)", output)
        self.assertIn("warning [license-unverified] skill 'alpha'", output)

    def test_strict_licenses_cli(self) -> None:
        self.set_alpha_license("unverified", "unknown")
        code, output = self.run_main("--strict-licenses")
        self.assertEqual(code, 1)
        self.assertIn("skillforge validation: FAILED", output)
        self.assertIn("(strict license mode)", output)
        self.assertIn("1 error(s), 0 warning(s)", output)

    def test_error_exit_code(self) -> None:
        (self.root / "README.md").unlink()
        code, output = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("error   [readme-missing]", output)
        self.assertIn("skillforge validation: FAILED", output)

    def test_strict_licenses_json_mode(self) -> None:
        self.set_alpha_license("unverified", "unknown")
        code, output = self.run_main("--strict-licenses", "--json")
        self.assertEqual(code, 1)
        data = json.loads(output)
        self.assertTrue(data["strict_licenses"])
        self.assertFalse(data["ok"])
        self.assertEqual([error["code"] for error in data["errors"]], ["license-unverified"])
        self.assertEqual(data["errors"][0]["level"], "error")

    def test_invalid_catalog_json_cli(self) -> None:
        write_text(self.root / "catalog.json", "{not json")
        code, output = self.run_main("--json")
        self.assertEqual(code, 1)
        data = json.loads(output)
        self.assertFalse(data["ok"])
        self.assertEqual(data["errors"][0]["code"], "catalog-json")

    def test_missing_catalog_cli(self) -> None:
        (self.root / "catalog.json").unlink()
        code, output = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("error   [catalog-missing]", output)
        self.assertIn("0 skills in 0 categories, 0 bundles", output)


class RealRepositoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = vs.validate_repo(REPO_ROOT)

    def test_repository_has_no_errors(self) -> None:
        self.assertEqual(self.report.errors, [])
        self.assertTrue(self.report.ok)

    def test_repository_has_no_warnings(self) -> None:
        self.assertEqual(self.report.warnings, [])

    def test_repository_stats(self) -> None:
        self.assertEqual(
            self.report.stats,
            {
                "categories": 4,
                "bundles": 4,
                "skills": 16,
                "original": 16,
                "third_party": 0,
                "active": 16,
                "reconstructed": 0,
                "pending": 0,
                "licenses_verified": 16,
                "licenses_declared": 0,
                "licenses_unverified": 0,
            },
        )

    def test_original_skills_ship_their_own_mit_license(self) -> None:
        catalog = json.loads((REPO_ROOT / "catalog.json").read_text(encoding="utf-8"))
        originals = [entry for entry in catalog["skills"] if entry["source"] == "original"]
        self.assertEqual(len(originals), 16)
        self.assertEqual(
            {entry["category"] for entry in originals},
            {"web-quality", "engineering", "writing", "product"},
        )
        for entry in originals:
            with self.subTest(skill=entry["name"]):
                self.assertEqual(entry["license"], "MIT")
                self.assertEqual(entry["license_status"], "verified")
                skill_dir = REPO_ROOT / entry["path"]
                self.assertTrue((skill_dir / "SKILL.md").is_file())
                license_text = (skill_dir / "LICENSE").read_text(encoding="utf-8")
                self.assertIn("MIT License", license_text)

    def test_strict_licenses_is_clean(self) -> None:
        report = vs.validate_repo(REPO_ROOT, strict_licenses=True)
        self.assertTrue(report.ok)
        self.assertEqual(report.warnings, [])
        self.assertEqual(report.errors, [])

    def test_default_cli_root_is_this_repository(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = vs.main(["--json"])
        self.assertEqual(code, 0)
        data = json.loads(buffer.getvalue())
        self.assertEqual(data["stats"]["skills"], 16)
        self.assertEqual(data["root"], str(REPO_ROOT))


if __name__ == "__main__":
    unittest.main()
