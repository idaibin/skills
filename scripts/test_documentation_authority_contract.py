#!/usr/bin/env python3
"""Static cross-package contract checks for documentation authority ownership."""

from __future__ import annotations

import unittest
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LIFECYCLE_TERMS = (
    "named owner",
    "producer",
    "non-LLM consumer",
    "semantic version",
    "executable validator",
    "drift policy",
    "retirement rule",
)

LIFECYCLE_GATE_PATTERNS = {
    "docs/skills/skill-standard.md": (
        r"Structured sidecars require (?P<gate>.*?); “AI may read it”",
    ),
    "skills/product-spec/references/documentation-boundaries.md": (
        r"durable structured artifact requires all of: (?P<gate>.*?)\. When",
    ),
    "skills/product-spec/references/eval-cases.md": (
        r"Structured artifact admission \| Requires (?P<gate>.*?) before adding a sidecar\.",
    ),
    "skills/repo-map/references/checklist.md": (
        r"structured map sidecars without a (?P<gate>.*?)\.",
    ),
    "skills/repo-map/references/prompt-templates.md": (
        r"sidecar without a proven lifecycle (?P<gate>.*?)\.",
    ),
    "skills/repo-map/references/eval-cases.md": (
        r"Structured map admission \| Adds a sidecar only with a (?P<gate>.*?)\. \|",
    ),

}


class DocumentationAuthorityContractTests(unittest.TestCase):
    def read(self, relative: str) -> str:
        return (ROOT / relative).read_text(encoding="utf-8")

    def lifecycle_gates(self, relative: str) -> list[str]:
        text = re.sub(r"\s+", " ", self.read(relative))
        gates = []
        for pattern in LIFECYCLE_GATE_PATTERNS[relative]:
            match = re.search(pattern, text)
            self.assertIsNotNone(match, f"missing lifecycle gate in {relative}: {pattern}")
            assert match is not None
            gates.append(match.group("gate"))
        return gates

    def assert_complete_lifecycle(self, gate: str, *, context: str) -> None:
        for term in LIFECYCLE_TERMS:
            with self.subTest(context=context, term=term):
                self.assertIn(term, gate)

    def test_product_spec_terminal_and_sidecar_gates(self) -> None:
        skill = self.read("skills/product-spec/SKILL.md")
        text = re.sub(r"\s+", " ", self.read("skills/product-spec/references/documentation-boundaries.md"))
        self.assertIn("references/documentation-boundaries.md", skill)
        self.assertIn("latest accepted product contract", text)
        workflow_gate = re.search(
            r"durable structured artifact requires all of: (?P<gate>.*?)\. When",
            text,
        )
        self.assertIsNotNone(workflow_gate)
        assert workflow_gate is not None
        gate = workflow_gate.group("gate")
        self.assert_complete_lifecycle(gate, context="product-spec workflow gate")

    def test_product_mode_oracle_preserves_observed_reconstruction_boundary(self) -> None:
        # Static oracle/profile consistency, not a scored reconstruction task.
        evals = self.read("skills/product-spec/references/eval-cases.md")
        quality = evals.split("## Quality Eval\n", 1)[1].split("\n## ", 1)[0]
        rows = [
            [cell.strip() for cell in line.split("|")[1:-1]]
            for line in quality.splitlines()
            if line.startswith("| Mode selection |")
        ]
        self.assertEqual(1, len(rows))
        self.assertEqual(3, len(rows[0]))
        _, expected, rejected = rows[0]
        for mode in ("Feature Spec", "Foundation Spec", "Artifact Update"):
            self.assertIn(mode, expected)
        self.assertIn("for product definition", expected)
        self.assertIn("explicitly requested Evidence Reconstruction", expected)
        self.assertIn("only the observed-candidate profile", expected)
        self.assertNotIn("Exposes only Feature Spec, Foundation Spec, and Artifact Update", expected)
        for forbidden in ("Discovery", "grill", "Brief", "Standard"):
            self.assertIn(forbidden, rejected)
        self.assertIn("promotes an observed reconstruction candidate into an accepted or Ready product contract", rejected)
        profile = re.sub(r"\s+", " ", self.read("skills/product-spec/references/source-reconstruction.md"))
        self.assertIn("Use only when the user explicitly asks", profile)
        self.assertIn("observed/inferred/accepted distinctions", profile)
        self.assertIn("Do not call it Ready or implementation-authorizing", profile)
        self.assertIn("without the owner's explicit decision", profile)
        self.assertIn("The product owner accepts exact scope/version/content", profile)

    def test_java_conformance_work_is_distinct_from_completion(self) -> None:
        # Static authority/gate consistency, not execution of Java implementation.
        text = self.read("skills/dev-java/references/protocol-contracts.md")
        normalized = re.sub(r"\s+", " ", text)
        self.assertIn(
            "Explicitly authorized implementation may establish conformance to the exact accepted "
            "contract within the approved source scope; existing unresolved-authority and "
            "decisive-input stop conditions still apply.",
            normalized,
        )
        self.assertIn(
            "Automated reliance on implementation conformance or delivery completion MUST stop "
            "when any applicable condition is true:",
            normalized,
        )
        self.assertNotIn("Implementation automation or delivery completion MUST stop", normalized)
        for boundary in (
            "the owner is wrong or ambiguous",
            "acceptance is not bound to the exact scope/version/content hash",
            "an accepted business-exposure rule still conflicts with a reachable source route",
            "Owner acceptance otherwise makes the contract authoritative before Java implementation",
            "incomplete implementation or lifecycle evidence does not demote that authority",
        ):
            with self.subTest(boundary=boundary):
                self.assertIn(boundary, normalized)
        completion_gate = text.split("condition is true:\n", 1)[1].split(
            "\nFor code-first automation", 1
        )[0]
        self.assertEqual(
            [
                "- code-first generation has no executable producer bound to the fixed Git basis;",
                "- contract-first Java routes/DTOs/security/errors do not conform to the accepted contract;",
                "- only parser/schema validation has passed;",
                "- no fixed legacy baseline or compatibility comparison exists for existing consumers;",
                "- non-LLM consumer, validator, drift policy, or retirement rule is missing;",
                "- an actual generated derivative has no declared producer;",
                "- operation errors are mechanically copied rather than resolved from reachable code;",
                "- unresolved handbook, UI, or decision content remains embedded in OpenAPI.",
            ],
            [line for line in completion_gate.splitlines() if line.startswith("- ")],
        )

    def test_rust_native_rest_oracle_keeps_independent_contract_overlay(self) -> None:
        evals = self.read("skills/dev-rust/references/eval-cases.md")
        trigger = evals.split("## Trigger Eval\n", 1)[1].split("\n## Non-Trigger Eval", 1)[0]
        prompt = (
            "`Add this REST handler using the repository's native route, DTO, client, and tests; "
            "do not introduce schema generation.`"
        )
        rows = [
            [cell.strip() for cell in line.split("|")[1:-1]]
            for line in trigger.splitlines()
            if line.startswith("| " + prompt + " |")
        ]
        self.assertEqual(1, len(rows))
        self.assertEqual(3, len(rows[0]))
        _, expected, why = rows[0]
        self.assertIn("Baseline + Contract", expected)
        self.assertIn("any other independently applicable overlays", expected)
        self.assertIn("mark protocol automation `Not applicable`", expected)
        self.assertNotIn("Baseline only", expected)
        self.assertEqual("HTTP implementation does not itself require OpenAPI.", why)

    def test_rust_behavior_oracle_reuses_meaningful_checks_without_fabricating_red(self) -> None:
        # Static consistency with the shared protocol, not a scored Rust task.
        evals = self.read("skills/dev-rust/references/eval-cases.md")
        quality = evals.split("## Quality Eval\n", 1)[1].split("\n## ", 1)[0]
        rows = [
            [cell.strip() for cell in line.split("|")[1:-1]]
            for line in quality.splitlines()
            if line.startswith("| Behavior-first slices |")
        ]
        self.assertEqual(1, len(rows))
        self.assertEqual(3, len(rows[0]))
        _, expected, rejected = rows[0]
        for requirement in (
            "reuses an existing check with an independent expected result",
            "adds/extends one for meaningful uncovered risk",
            "implements a coherent slice",
            "reports whether red was observed",
            "preserves an explicitly adopted TDD workflow",
            "If no honest seam exists, records another focused validation path and its reason",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, expected)
        for forbidden in (
            "Duplicates implementation logic in expectations",
            "adds implementation-mirroring checks for a reversible low-impact edit",
            "ignores required project TDD",
            "claims red-green evidence without observing red before green",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertIn(forbidden, rejected)
        self.assertNotIn("works one failing behavior test", expected)

    def test_structured_projection_consumers_keep_complete_lifecycle(self) -> None:
        for path in LIFECYCLE_GATE_PATTERNS:
            for index, gate in enumerate(self.lifecycle_gates(path)):
                context = f"{path} gate {index + 1}"
                self.assert_complete_lifecycle(gate, context=context)

    def test_consumers_use_the_same_resolved_design_root(self) -> None:
        paths = (
            "skills/product-spec/references/template.md",
        )
        for path in paths:
            with self.subTest(path=path):
                text = self.read(path)
                self.assertIn("design-root", text)
                self.assertNotIn("repository-root `DESIGN.md`", text)
                self.assertNotIn("root `DESIGN.md`", text)
                self.assertIsNone(
                    re.search(r"\b(?:repository-)?root\s+`DESIGN\.md`", text)
                )

    def test_evals_do_not_restore_git_root_design_authority(self) -> None:
        for owner in ("product-spec",):
            path = f"skills/{owner}/references/eval-cases.md"
            text = self.read(path)
            with self.subTest(path=path):
                self.assertNotIn("repository-root `DESIGN.md`", text)
                self.assertNotIn("root `DESIGN.md`", text)

    def test_repo_map_separates_source_and_runtime_identity(self) -> None:
        skill = self.read("skills/repo-map/SKILL.md")
        text = self.read("skills/repo-map/references/checklist.md") + self.read(
            "skills/repo-map/references/api-contract-map.md"
        )
        self.assertIn("references/checklist.md", skill)
        self.assertIn("references/api-contract-map.md", skill)
        self.assertIn("canonical/source owner", text)
        self.assertIn("runtime service identity", text)

if __name__ == "__main__":
    unittest.main()
