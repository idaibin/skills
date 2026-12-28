#!/usr/bin/env python3
"""Static checks for ask-ai provider adapters and browser backend handoffs."""

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class BrowserBackendContractTests(unittest.TestCase):
    def read(self, relative: str) -> str:
        return (ROOT / relative).read_text(encoding="utf-8")

    def test_shared_protocol_copies_match(self) -> None:
        canonical = self.read("protocols/browser-operation-v1.md")
        for path in (
            "skills/ask-ai/references/browser-operation-protocol.md",
        ):
            with self.subTest(path=path):
                self.assertEqual(canonical, self.read(path))

    def test_capability_snapshot_exposes_backend_classes(self) -> None:
        protocol = self.read("protocols/browser-operation-v1.md")
        for field in (
            "deterministic_automation",
            "agentic_navigation",
        ):
            with self.subTest(field=field):
                self.assertIn(f"{field}:", protocol)

    def test_handoff_carries_constraints_and_backend_evidence(self) -> None:
        protocol = self.read("protocols/browser-operation-v1.md")
        for term in (
            "execution_constraints:",
            "action_shape:",
            "allowed_origins:",
            "max_steps:",
            "max_actions:",
            "execution:",
            "backend:",
            "selection_reason:",
            "budget_used:",
            "worker_runtime_model:",
            "ownership_key:",
            "tab_owner:",
            "owner_id:",
            "exclusive:",
            "restoration:",
            "post_readback:",
            "response_capture:",
            "response_container_id:",
            "file_sha256:",
            "readback_verified:",
        ):
            with self.subTest(term=term):
                self.assertIn(term, protocol)

    def test_agentic_handoff_cannot_carry_write_authority(self) -> None:
        protocol = self.read("protocols/browser-operation-v1.md")
        self.assertIn("An LLM browser agent handoff must use", protocol)
        self.assertIn("`external_write: not-authorized`", protocol)
        self.assertIn("only read, navigate, and capture classes", protocol)
        self.assertIn("end the agentic handoff and require a new", protocol)
        self.assertIn("deterministic handoff with fresh identity, target, authorization, and operation ID", protocol)

    def test_provider_adapter_contract_is_linked_and_evaluated(self) -> None:
        adapter = self.read("skills/ask-ai/references/provider-adapter.md")
        skill = self.read("skills/ask-ai/SKILL.md")
        routing = self.read("skills/ask-ai/references/provider-routing.md")
        evals = self.read("skills/ask-ai/references/eval-cases.md")
        for operation in (
            "discover_target",
            "verify_identity",
            "resolve_context",
            "create_conversation",
            "submit",
            "capture_response",
            "reconcile_submission",
        ):
            with self.subTest(operation=operation):
                self.assertIn(f"{operation}:", adapter)
        self.assertIn("provider-adapter.md", skill)
        self.assertIn("ask-ai-provider-adapter/v1", routing)
        self.assertIn("Provider adapter conformance", evals)
        self.assertIn("Provider conversation reuse", evals)

    def test_project_work_and_cloud_environment_targets_do_not_alias(self) -> None:
        skill = self.read("skills/ask-ai/SKILL.md")
        provider = self.read("skills/ask-ai/references/provider-chatgpt.md")
        evals = self.read("skills/ask-ai/references/eval-cases.md")
        source = skill + provider
        for term in (
            "`project-work`",
            "`cloud-environment-settings`",
            "/codex/cloud/settings/environment",
            "forbidden for `project-work`",
        ):
            with self.subTest(term=term):
                self.assertIn(term, source)
        self.assertIn("Never visit environment settings", evals)
        self.assertIn("different target kind and cannot recover", evals)

    def test_target_binding_and_canonical_restoration_in_catalog(self) -> None:
        paths = (
            "skills/ask-ai/references/provider-chatgpt.md",
        )
        for path in paths:
            text = self.read(path)
            with self.subTest(path=path):
                self.assertIn("target kind", text.lower())
                self.assertIn("tab identity", text)
                self.assertIn("restoration", text.lower())
                self.assertIn("fingerprint", text.lower())

        self.assertIn("references/provider-chatgpt.md", self.read("skills/ask-ai/SKILL.md"))

        for path in (
            "skills/ask-ai/references/eval-cases.md",
        ):
            text = self.read(path)
            with self.subTest(path=path):
                self.assertIn("Canonical restoration record", text)
                self.assertIn("old, duplicate, or conflicting", text)

    def test_protocol_requires_closed_local_preflight_and_completion_receipt(self) -> None:
        protocol = self.read("protocols/browser-operation-v1.md")
        for term in (
            "connected extension connector",
            "verified account/session",
            "exact tab identity",
            "native group identity",
            "cannot return `ready` or authorize `claim_verified_tab`",
            "debug enablement or initialization",
            "canonical restoration receipt",
            "remain `captured`",
        ):
            with self.subTest(term=term):
                self.assertIn(term, protocol)


if __name__ == "__main__":
    unittest.main()
