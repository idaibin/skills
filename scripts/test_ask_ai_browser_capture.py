#!/usr/bin/env python3
"""Focused tests for Ask AI browser capture persistence."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "skills" / "ask-ai" / "scripts" / "browser_capture_artifacts.py"
SPEC = importlib.util.spec_from_file_location("browser_capture_artifacts", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class Args:
    repo: str
    review_id: str
    provider: str
    operation_id: str
    conversation_id: str
    response_container_id: str


class BrowserCaptureTests(unittest.TestCase):
    def test_repositoryless_task_local_parent_is_supported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(parent.resolve(), MODULE.task_local_parent(str(parent)))

    def test_repositoryless_task_local_parent_rejects_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target"
            target.mkdir()
            link = root / "link"
            link.symlink_to(target, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "non-symlink directory"):
                MODULE.task_local_parent(str(link))

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        # Match the resolved paths used by the capture writer, including macOS /var.
        self.repo = Path(self.temporary.name).resolve()
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        (self.repo / ".gitignore").write_text(".codex/\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", ".gitignore"], check=True)
        self.parent = self.repo / ".codex" / "reviews"
        self.parent.mkdir(parents=True)
        (self.parent / "review-1-package.md").write_text("frozen package\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def args(self) -> Args:
        args = Args()
        args.repo = str(self.repo)
        args.review_id = "review-1"
        args.provider = "chatgpt"
        args.operation_id = "round-1:chatgpt:capture"
        args.conversation_id = "conversation-1"
        args.response_container_id = "response-1"
        return args

    def test_prepare_and_finalize_produce_verified_receipt(self) -> None:
        prepared = MODULE.prepare(self.args())
        self.assertEqual(prepared["status"], "prepared")
        expected = {
            "package",
            "invocation",
            "events",
            "response_partial",
            "response_final",
        }
        self.assertEqual(set(prepared["artifacts"]), expected)
        partial = self.parent / "review-1-response.partial.md"
        partial.write_text("完整外部回复", encoding="utf-8")
        captured = MODULE.finalize(self.args())
        receipt = captured["response_capture"]
        self.assertEqual(captured["status"], "captured")
        self.assertTrue(receipt["content"]["complete"])
        self.assertFalse(receipt["content"]["truncated"])
        self.assertEqual(receipt["content"]["character_count"], 6)
        self.assertTrue(receipt["artifact"]["readback_verified"])
        invocation = json.loads((self.parent / "review-1-invocation.json").read_text())
        self.assertEqual(invocation["state"], "captured")

    def test_verified_capture_retains_one_full_copy(self) -> None:
        paths = MODULE.paths_for(self.parent, self.args().review_id)
        MODULE.prepare(self.args())
        body = b"Review evidence. " * 65536
        paths["response_partial"].write_bytes(body)
        result = MODULE.finalize(self.args())
        self.assertEqual(result["status"], "captured")
        self.assertEqual(result["partial_disposition"], "cleared-verified-duplicate")
        self.assertEqual(paths["response_final"].read_bytes(), body)
        self.assertEqual(paths["response_partial"].read_bytes(), b"")
        invocation = json.loads(paths["invocation"].read_bytes())
        self.assertNotIn("response_partial", invocation["artifacts"])
        for artifact in invocation["artifacts"].values():
            self.assertEqual(artifact, MODULE.read_receipt(Path(artifact["path"])))
        self.assertEqual(result["response_capture"]["content"]["sha256"], MODULE.sha256_bytes(body))

    def test_failed_invocation_commit_keeps_partial_for_recovery(self) -> None:
        paths = MODULE.paths_for(self.parent, self.args().review_id)
        MODULE.prepare(self.args())
        paths["response_partial"].write_bytes(b"response")
        original = MODULE.atomic_write

        def fail_receipt(path, data):
            if path == paths["invocation"]:
                raise OSError("simulated failed commit")
            original(path, data)

        with patch.object(MODULE, "atomic_write", side_effect=fail_receipt):
            with self.assertRaisesRegex(OSError, "failed commit"):
                MODULE.finalize(self.args())
        self.assertEqual(paths["response_partial"].read_bytes(), b"response")
        self.assert_capture_prepared(paths)
        self.assertEqual(MODULE.finalize(self.args())["status"], "captured")
        self.assertEqual(len(paths["events"].read_bytes().splitlines()), 2)

    def test_changed_partial_is_not_cleared_after_receipt(self) -> None:
        paths = MODULE.paths_for(self.parent, self.args().review_id)
        MODULE.prepare(self.args())
        paths["response_partial"].write_bytes(b"original")
        original = MODULE.atomic_write

        def concurrent_write(path, data):
            original(path, data)
            if path == paths["invocation"]:
                paths["response_partial"].write_bytes(b"separate unfinished evidence")

        with patch.object(MODULE, "atomic_write", side_effect=concurrent_write):
            result = MODULE.finalize(self.args())
        self.assertEqual(result["partial_disposition"], "retained")
        self.assertEqual(paths["response_partial"].read_bytes(), b"separate unfinished evidence")
        self.assertEqual(paths["response_final"].read_bytes(), b"original")

    def test_damaged_final_does_not_clear_the_recovery_source(self) -> None:
        paths = MODULE.paths_for(self.parent, self.args().review_id)
        MODULE.prepare(self.args())
        paths["response_partial"].write_bytes(b"original")
        original = MODULE.atomic_write

        def disrupt_final(path, data):
            original(path, data)
            if path == paths["invocation"]:
                paths["response_final"].write_bytes(b"damaged")

        with patch.object(MODULE, "atomic_write", side_effect=disrupt_final):
            with self.assertRaisesRegex(ValueError, "changed before scratch cleanup"):
                MODULE.finalize(self.args())
        self.assertEqual(paths["response_partial"].read_bytes(), b"original")
        self.assert_capture_prepared(paths)
        self.assertEqual(MODULE.finalize(self.args())["status"], "captured")
        self.assertEqual(len(paths["events"].read_bytes().splitlines()), 2)
        self.assertEqual(paths["response_final"].read_bytes(), b"original")

    def assert_capture_prepared(self, paths) -> None:
        invocation = json.loads(paths["invocation"].read_bytes())
        self.assertEqual(invocation["state"], "prepared")
        self.assertNotIn("response_capture", invocation)
        events = [json.loads(line) for line in paths["events"].read_bytes().splitlines()]
        self.assertEqual([event["state"] for event in events], ["prepared"])

    def test_finalize_rejects_missing_identity_or_empty_partial(self) -> None:
        MODULE.prepare(self.args())
        args = self.args()
        args.response_container_id = ""
        with self.assertRaisesRegex(ValueError, "stable conversation"):
            MODULE.finalize(args)
        args.response_container_id = "response-1"
        with self.assertRaisesRegex(ValueError, "response.partial is empty"):
            MODULE.finalize(args)

    def test_cli_distinguishes_prepare_failure_from_unverified_completion(self) -> None:
        common = [
            "--artifact-parent", str(self.parent), "--review-id", self.args().review_id,
            "--operation-id", self.args().operation_id,
        ]
        for command, extra, expected in (
            ("prepare", ["--provider", "chatgpt"], "package-only"),
            ("finalize", ["--conversation-id", "conversation-1",
                          "--response-container-id", "response-1"], "completion-not-verified"),
        ):
            with self.subTest(command=command):
                MODULE.prepare(self.args())
                try:
                    result = subprocess.run(
                        [sys.executable, str(MODULE_PATH), command, *common, *extra],
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(json.loads(result.stdout)["status"], expected)
                finally:
                    for role, path in MODULE.paths_for(self.parent, self.args().review_id).items():
                        if role != "package":
                            path.unlink()

    def test_prepare_rejects_non_ignored_parent(self) -> None:
        (self.repo / ".gitignore").write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "not ignored"):
            MODULE.prepare(self.args())

    def test_review_id_cannot_escape_capture_parent(self) -> None:
        args = self.args()
        args.review_id = "../escape"
        with self.assertRaisesRegex(ValueError, "invalid review_id"):
            MODULE.prepare(args)


if __name__ == "__main__":
    unittest.main()
