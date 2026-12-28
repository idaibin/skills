#!/usr/bin/env python3
"""Prevent personal or project-specific evidence from entering public packages."""

from __future__ import annotations

import json
import importlib.util
import re
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIGEST_SCRIPT = ROOT / "scripts" / "skill-package-digest.py"
DIGEST_SPEC = importlib.util.spec_from_file_location("skill_package_digest", DIGEST_SCRIPT)
assert DIGEST_SPEC and DIGEST_SPEC.loader
DIGEST = importlib.util.module_from_spec(DIGEST_SPEC)
DIGEST_SPEC.loader.exec_module(DIGEST)
PUBLIC_ROOTS = [
    ROOT / "AGENTS.md",
    ROOT / "README.md",
    ROOT / "INSTALL.md",
    ROOT / "skills-index.json",
    ROOT / "skills.sh.json",
    ROOT / "docs",
    ROOT / "protocols",
    ROOT / "scripts",
    ROOT / "skills",
]
TEXT_SUFFIXES = {".json", ".md", ".py", ".sh", ".yaml", ".yml"}
HOME_PATH = re.compile(r"/(?:Users|home)/[^/\s`]+/")
UUID_VALUE = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-5][0-9a-fA-F]{3}-"
    r"[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}\b"
)
EMAIL_ADDRESS = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PRIVATE_IPV4 = re.compile(
    r"\b(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|"
    r"172\.(?:1[6-9]|2[0-9]|3[01])(?:\.\d{1,3}){2})\b"
)
PRIVATE_HOST = re.compile(r"https?://[^/\s`]+\.(?:internal|local)\b", re.IGNORECASE)
WINDOWS_HOME = re.compile(r"\b[A-Za-z]:\\Users\\[^\\\s`]+\\")
SECRET_SHAPE = re.compile(
    r"(?:AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|"
    r"-----BEGIN [A-Z ]+PRIVATE KEY-----)"
)
PERSONAL_RUNTIME_NAMES = tuple("AI " + suffix for suffix in ("Review", "Design", "Exec"))
# Boundary guards keep replacement IDs such as "repository-audit-frontend-normal" from
# matching while bare owner mentions (including backticked or wildcard forms) do.
RETIRED_OWNER_RE = re.compile(
    r"(?<![a-z0-9-])(?:audit-(?:frontend|java|rust|\*)|repo-(?:audit|review|delivery)|ops-(?:browser|client|device))(?![a-z0-9-])"
)
STALE_OWNER_SURFACES = [
    ROOT / "AGENTS.md",
    ROOT / "README.md",
    ROOT / "INSTALL.md",
    ROOT / "CLAUDE.md",
    ROOT / "skills" / "AGENTS.md",
    ROOT / "skills" / "CLAUDE.md",
    ROOT / "docs" / "standards",
    ROOT / "docs" / "skills",
    ROOT / "evals" / "skill-routing-cases.json",
    ROOT / "skills",
    ROOT / "protocols",
]


def public_text_files() -> list[Path]:
    files: list[Path] = []
    for entry in PUBLIC_ROOTS:
        if entry.is_file():
            files.append(entry)
            continue
        files.extend(
            path
            for path in entry.rglob("*")
            if path.is_file() and path.suffix in TEXT_SUFFIXES
        )
    return sorted(files)


class PublicContentHygieneTests(unittest.TestCase):
    def test_sensitive_shape_detectors_cover_supported_examples(self) -> None:
        self.assertRegex("/" + "Users/example/work", HOME_PATH)
        self.assertRegex("/" + "home/example/work", HOME_PATH)
        self.assertRegex("C:" + r"\Users\example\work", WINDOWS_HOME)
        self.assertRegex("person" + "@" + "example.invalid", EMAIL_ADDRESS)
        for address in (
            ".".join(("10", "1", "2", "3")),
            ".".join(("172", "16", "2", "3")),
            ".".join(("192", "168", "2", "3")),
        ):
            with self.subTest(address=address):
                self.assertRegex(address, PRIVATE_IPV4)
        self.assertRegex("https://service" + ".internal/path", PRIVATE_HOST)

    def test_public_text_has_no_common_sensitive_value_shapes(self) -> None:
        findings: list[str] = []
        for path in public_text_files():
            text = path.read_text(encoding="utf-8")
            if HOME_PATH.search(text):
                findings.append(f"{path.relative_to(ROOT)}: local home path")
            if WINDOWS_HOME.search(text):
                findings.append(f"{path.relative_to(ROOT)}: Windows home path")
            if UUID_VALUE.search(text):
                findings.append(f"{path.relative_to(ROOT)}: UUID-like value")
            if EMAIL_ADDRESS.search(text):
                findings.append(f"{path.relative_to(ROOT)}: email address")
            if PRIVATE_IPV4.search(text):
                findings.append(f"{path.relative_to(ROOT)}: private IPv4 address")
            if PRIVATE_HOST.search(text):
                findings.append(f"{path.relative_to(ROOT)}: private hostname")
            if SECRET_SHAPE.search(text):
                findings.append(f"{path.relative_to(ROOT)}: secret-like value")
        self.assertEqual([], findings)

    def test_public_runtime_contracts_have_no_known_personal_names(self) -> None:
        findings: list[str] = []
        runtime_roots = (ROOT / "skills", ROOT / "protocols", ROOT / "scripts")
        for entry in runtime_roots:
            for path in entry.rglob("*"):
                if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
                    continue
                text = path.read_text(encoding="utf-8")
                for name in PERSONAL_RUNTIME_NAMES:
                    if name in text:
                        findings.append(f"{path.relative_to(ROOT)}: personal runtime name {name}")
        self.assertEqual([], findings)

    def test_visual_fixture_is_explicitly_synthetic_and_generically_named(self) -> None:
        fixture = (
            ROOT
            / "skills"
            / "dev-frontend"
            / "assets"
            / "frontend-visual-evidence.example.json"
        )
        payload = json.loads(fixture.read_text(encoding="utf-8"))
        self.assertEqual("synthetic-visual-evidence-example", payload["task_id"])
        self.assertEqual("Synthetic selected visual reference", payload["selected_source"]["identity"])
        self.assertEqual("synthetic-source-001", payload["selected_source"]["revision"])
        self.assertEqual("synthetic approver", payload["selected_source"]["approval"]["approved_by"])

    def test_visual_fixture_has_no_duplicate_json_keys(self) -> None:
        fixture = (
            ROOT
            / "skills"
            / "dev-frontend"
            / "assets"
            / "frontend-visual-evidence.example.json"
        )

        def reject_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
            result: dict[str, object] = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError(f"duplicate JSON key: {key}")
                result[key] = value
            return result

        json.loads(fixture.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicates)

    def test_live_agent_cases_and_fixture_are_synthetic(self) -> None:
        cases_path = ROOT / "evals/live-agent-cases.json"
        fixture_root = ROOT / "evals/fixtures/live-agent-dev-frontend"
        payload = json.loads(cases_path.read_text(encoding="utf-8"))
        self.assertEqual("skill-live-agent-cases/v1", payload["schema_version"])
        self.assertEqual("evals/fixtures/live-agent-dev-frontend", payload["fixture_root"])
        self.assertEqual(
            {"explicit", "implicit"},
            {case["mode"] for case in payload["cases"]},
        )
        self.assertTrue((fixture_root / "AGENTS.md").is_file())
        self.assertTrue((fixture_root / "src/components/neutral-panel.ts").is_file())
        for path in [cases_path, *fixture_root.rglob("*")]:
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, HOME_PATH)
            self.assertNotRegex(text, r"https?://")
            self.assertNotIn(".." + "/", text)

    def test_active_contracts_do_not_reference_retired_owners(self) -> None:
        """Active Skills, protocols and validation must not invoke retired owners.

        Retirement records (live-canary-summary), generated baseline reports,
        regression-test fixtures, and ignored task history may legitimately name
        the retired owners; the surfaces below are current contracts only.
        """
        findings: list[str] = []
        for entry in STALE_OWNER_SURFACES:
            paths = (
                [entry]
                if entry.is_file()
                else [
                    path
                    for path in entry.rglob("*")
                    if path.is_file() and path.suffix in TEXT_SUFFIXES
                ]
            )
            for path in paths:
                text = path.read_text(encoding="utf-8")
                for match in RETIRED_OWNER_RE.finditer(text):
                    findings.append(
                        f"{path.relative_to(ROOT)}: retired owner {match.group(0)}"
                    )
        self.assertEqual([], findings)

    def test_live_canary_summary_tracks_current_package_inventory(self) -> None:
        summary = (ROOT / "docs" / "quality" / "live-canary-summary.md").read_text(
            encoding="utf-8"
        )
        expected = DIGEST.digest_paths(ROOT, DIGEST.DEFAULT_SCOPE)
        inventory = summary.split("## Current package byte inventory", 1)[1].split("## Dev Tests candidate basis", 1)[0]
        self.assertIn(f"Package digest: `{expected}`", inventory)
        self.assertIn("do not establish behavior for this inventory", inventory)
        basis = summary.split("## Current Results", 1)[0]
        index = json.loads((ROOT / "skills-index.json").read_text(encoding="utf-8"))
        self.assertIn(f"all {len(index['packages'])} packages", basis)
        self.assertIn("`skills-index.json`", basis)

    def test_live_canary_digest_covers_every_installed_parity_package(self) -> None:
        index = json.loads((ROOT / "skills-index.json").read_text(encoding="utf-8"))
        expected = {f"skills/{package['name']}" for package in index["packages"]}
        self.assertEqual(expected, set(DIGEST.DEFAULT_SCOPE))
        baseline = DIGEST.digest_paths(ROOT, DIGEST.DEFAULT_SCOPE)
        for package in DIGEST.DEFAULT_SCOPE:
            with self.subTest(package=package):
                narrowed = tuple(path for path in DIGEST.DEFAULT_SCOPE if path != package)
                self.assertNotEqual(baseline, DIGEST.digest_paths(ROOT, narrowed))

    def test_installed_parity_detects_each_package_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            installed_root = Path(temporary)
            for relative in DIGEST.DEFAULT_SCOPE:
                shutil.copytree(ROOT / relative, installed_root / relative)
            baseline = DIGEST.file_hashes(ROOT, DIGEST.DEFAULT_SCOPE)
            self.assertEqual(baseline, DIGEST.file_hashes(installed_root, DIGEST.DEFAULT_SCOPE))
            for relative in DIGEST.DEFAULT_SCOPE:
                with self.subTest(package=relative):
                    skill_file = installed_root / relative / "SKILL.md"
                    original = skill_file.read_text(encoding="utf-8")
                    skill_file.write_text(original + "\nsynthetic drift\n", encoding="utf-8")
                    self.assertNotEqual(
                        baseline,
                        DIGEST.file_hashes(installed_root, DIGEST.DEFAULT_SCOPE),
                    )
                    skill_file.write_text(original, encoding="utf-8")

    def test_live_canary_digest_ignores_python_cache_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for relative in DIGEST.DEFAULT_SCOPE:
                shutil.copytree(ROOT / relative, root / relative)
            baseline = DIGEST.digest_paths(root, DIGEST.DEFAULT_SCOPE)
            cache = root / DIGEST.DEFAULT_SCOPE[0] / "scripts" / "__pycache__"
            cache.mkdir(parents=True, exist_ok=True)
            (cache / "generated.cpython-314.pyc").write_bytes(b"generated cache")
            self.assertEqual(baseline, DIGEST.digest_paths(root, DIGEST.DEFAULT_SCOPE))


if __name__ == "__main__":
    unittest.main()
