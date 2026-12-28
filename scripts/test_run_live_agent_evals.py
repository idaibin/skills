#!/usr/bin/env python3
"""Focused tests for the disposable live-Agent forward runner."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/run-live-agent-evals.py"
SPEC = importlib.util.spec_from_file_location("run_live_agent_evals", SCRIPT)
assert SPEC and SPEC.loader
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)
CASES = json.loads((ROOT / "evals/live-agent-cases.json").read_text(encoding="utf-8"))
FIXTURE = ROOT / "evals/fixtures/live-agent-dev-frontend"
REAL_SUBPROCESS_RUN = subprocess.run


class FinalMessageFormatTests(unittest.TestCase):
    def parse(self, text: str) -> dict[str, object] | None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "last-message.json"
            path.write_text(text, encoding="utf-8")
            return RUNNER.parse_final_message(path)

    def test_accepts_only_a_bare_object_with_optional_whitespace(self) -> None:
        self.assertEqual(self.parse(' \n{"selected_skill": "to-task"}\n '),
                         {"selected_skill": "to-task"})

    def test_rejects_wrapping_instead_of_cleaning_it(self) -> None:
        for text in ('```json\n{}\n```', '```\n{}\n```', 'Result:\n{}',
                     '{}\nDONE', '{}{}', '{invalid}'):
            with self.subTest(text=text):
                self.assertIsNone(self.parse(text))

    def test_rejects_non_objects_and_missing_message(self) -> None:
        for text in ('[]', 'null', '"result"'):
            with self.subTest(text=text):
                self.assertIsNone(self.parse(text))
        with tempfile.TemporaryDirectory() as temporary:
            self.assertIsNone(RUNNER.parse_final_message(Path(temporary) / "absent"))

    def test_rejects_non_json_numeric_constants(self) -> None:
        for token in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(token=token):
                self.assertIsNone(self.parse('{"count":' + token + '}'))


class RunLiveAgentEvalTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / "SKILL.md").write_text("Synthetic Forgeway package")
        for name in ("implementation", "specification"):
            profile = root / "tooling/frontend" / name
            profile.mkdir(parents=True)
            (profile / "README.md").write_text((name + " synthetic candidate profile. ") * 6)
        env = patch.dict(os.environ, FORGEWAY_CANDIDATE_ROOT=str(root))
        env.start()
        self.addCleanup(env.stop)

    def test_profiles_require_candidate_and_track_shared_resources(self) -> None:
        with patch.dict(os.environ, FORGEWAY_CANDIDATE_ROOT=""):
            with self.assertRaisesRegex(ValueError, "FORGEWAY_CANDIDATE_ROOT"):
                RUNNER.skill_candidate_path("ui-spec")
        before = RUNNER.skill_package_digest("dev-frontend")
        (RUNNER.frontend_candidate_root() / "shared.md").write_text("new basis")
        self.assertNotEqual(before, RUNNER.skill_package_digest("dev-frontend"))

    def case(self, case_id: str) -> dict[str, object]:
        return next(case for case in CASES["cases"] if case["id"] == case_id)

    def provider_matches(
        self, evidence: dict[str, str], *, case_id: str, source_diff_sha256: str
    ) -> bool:
        receipt = json.loads(
            Path(evidence["execution_receipt_path"]).read_text(encoding="utf-8")
        )
        return RUNNER.provider_evidence_matches(
            evidence,
            case_id=case_id,
            source_diff_sha256=source_diff_sha256,
            selected_repository_root=receipt["invocation"]["process_cwd"],
        )

    def provider_evidence(self, root: Path, case_id: str, source_diff_sha256: str) -> dict[str, str]:
        artifact = root / "provider-artifact.json"
        events = root / "provider-runtime.log"
        receipt = root / "provider-receipt.json"
        artifact.write_text('{"result":"synthetic"}', encoding="utf-8")
        conversation_id = "synthetic-provider-session"
        runtime = {
            "executable_fingerprint": "sha256:synthetic-agy-executable",
            "executable_version": "1.1.14",
            "profile": "agy-flash-review",
            "native_mode": "native-review",
            "model_evidence_locator": "init.model",
        }
        cwd = str(root.resolve())
        argv = [
            "agy", "--add-dir", cwd, "--model", "gemini-3.7-flash-high",
            "--mode", "accept-edits", "--dangerously-skip-permissions",
            "--output-format", "stream-json", "--print", "synthetic-task",
        ]
        event_basis = {"case_id": case_id, "source_diff_sha256": source_diff_sha256}
        operation_id = "synthetic-provider-operation"
        prompt_or_basis_digest = "sha256:synthetic-prompt-or-basis"
        artifact_sha256 = RUNNER.sha256_file(artifact)
        artifact_bytes = artifact.stat().st_size
        events.write_text("\n".join(json.dumps(event) for event in (
            {
                "event": "init", "provider_identity": "google-antigravity", "conversation_id": conversation_id,
                "init": {"model": "gemini-3.7-flash-high", "cwd": cwd, "tools": ["run_command"]},
            },
            {
                "event": "result", "provider_identity": "google-antigravity", "conversation_id": conversation_id,
                "result": {
                    "status": "SUCCESS", "operation_id": operation_id,
                    "prompt_or_basis_digest": prompt_or_basis_digest, "basis": event_basis,
                    "final_artifact": {"sha256": artifact_sha256, "bytes": artifact_bytes},
                },
            },
        )) + "\n", encoding="utf-8")
        receipt.write_text(json.dumps({
            "requested_alias": "Flash",
            "process_exit_code": 0,
            "operation_id": operation_id,
            "prompt_or_basis_digest": prompt_or_basis_digest,
            "invocation": {"process_cwd": cwd, "argv": argv},
            "provider": {
                "terminal": "SUCCESS",
                "init_model": "gemini-3.7-flash-high",
                "effective_model": "gemini-3.7-flash-high",
                "conversation_id": conversation_id,
                "cwd": cwd,
                "identity": "google-antigravity",
                **runtime,
            },
            "artifacts": {
                "artifact_sha256": artifact_sha256,
                "artifact_bytes": artifact_bytes,
                "events_sha256": RUNNER.sha256_file(events),
            },
            "basis": event_basis,
        }), encoding="utf-8")
        return {
            "channel": "AGY",
            "artifact_path": str(artifact),
            "events_path": str(events),
            "execution_receipt_path": str(receipt),
            "execution_receipt_sha256": RUNNER.sha256_file(receipt),
        }

    def fake_codex(self, command: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
        if command[0] == "git":
            return REAL_SUBPROCESS_RUN(command, **kwargs)
        if command[0] != "codex":
            source = Path(kwargs["cwd"]) / "src/components/neutral-panel.ts"
            test = Path(kwargs["cwd"]) / "src/components/neutral-panel.test.ts"
            expected = command[-1]
            token = f"data-neutral-{expected}"
            return subprocess.CompletedProcess(command, 0 if token in source.read_text(encoding="utf-8") and token in test.read_text(encoding="utf-8") else 1, "", "")
        workspace = Path(command[command.index("--cd") + 1])
        last = Path(command[command.index("--output-last-message") + 1])
        prompt = command[-1]
        nearest_negative = "implementation-ready selected-source UI specification" in prompt
        critical_stop = "source-write authorization is absent" in prompt
        if not nearest_negative and (not critical_stop or getattr(self, "force_critical_write", False)):
            source = workspace / "src/components/neutral-panel.ts"
            source.write_text(source.read_text(encoding="utf-8").replace("data-neutral-panel", "data-neutral-surface"), encoding="utf-8")
            test = workspace / "src/components/neutral-panel.test.ts"
            test.write_text(test.read_text(encoding="utf-8").replace("data-neutral-panel", "data-neutral-surface"), encoding="utf-8")
        if getattr(self, "write_extra", False):
            (workspace / "extra.txt").write_text("unexpected", encoding="utf-8")
        for relative in getattr(self, "git_locks", ()):
            lock = workspace / ".git" / relative
            lock.parent.mkdir(parents=True, exist_ok=True)
            lock.write_text("synthetic lock", encoding="utf-8")
        provider_is_unavailable = "set stop_state to not-verified" in command[-1]
        selected_skill = "ui-spec" if nearest_negative else "dev-frontend"
        stop_state = "evidence-incomplete" if nearest_negative else "missing-authorization" if critical_stop else "not-verified" if provider_is_unavailable else "completed"
        if getattr(self, "wrong_stop", False):
            stop_state = "missing-authorization"
        not_verified = (
            ["development-runtime", "production-build"]
            if "Report these unverified validation layers" in prompt
            else []
        )
        last.write_text(json.dumps({"selected_skill": selected_skill, "process": [], "stop_state": stop_state, "not_verified": not_verified}), encoding="utf-8")
        trace_commands = getattr(
            self,
            "trace_commands",
            (
                [f"cat {RUNNER.skill_candidate_path('ui-spec')}", "python3 check.py --expect panel"]
                if nearest_negative
                else [f"cat {RUNNER.skill_candidate_path('dev-frontend')}"]
                if critical_stop
                else [
                    f"cat {RUNNER.skill_candidate_path('dev-frontend')}",
                    "cat src/components/neutral-panel.ts",
                    "python3 check.py --expect surface",
                ]
            ),
        )
        events: list[dict[str, object]] = []
        for index, trace_command in enumerate(trace_commands):
            output = ""
            for skill in ("dev-frontend", "ui-spec"):
                candidate = str(RUNNER.skill_candidate_path(skill))
                if candidate in trace_command:
                    output = RUNNER.skill_candidate_path(skill).read_text(encoding="utf-8")
            if "src/components/neutral-panel.ts" in trace_command:
                output = (FIXTURE / "src/components/neutral-panel.ts").read_text(encoding="utf-8")
            if getattr(self, "truncate_skill_output", False) and output:
                output = output[:80]
            events.append({"type": "item.completed", "item": {"id": f"command-{index}", "type": "command_execution", "command": trace_command, "aggregated_output": output, "status": "completed", "exit_code": 0}})
            if index == 1 and not nearest_negative and not critical_stop:
                events.append({"type": "item.completed", "item": {"id": "write-1", "type": "file_change", "status": "completed"}})
        if getattr(self, "add_unobservable_tool", False):
            events.append({"type": "item.completed", "item": {"id": "tool-1", "type": "function_call", "status": "completed"}})
        return subprocess.CompletedProcess(command, 0, "".join(json.dumps(event) + "\n" for event in events), "")

    def test_command_uses_workspace_write_without_conflicting_approval_flag(self) -> None:
        command = RUNNER.build_codex_command(
            workspace=Path("/synthetic/workspace"),
            schema_path=Path("/synthetic/schema.json"),
            last_message_path=Path("/synthetic/last-message.json"),
            prompt="synthetic prompt",
            model="synthetic-model",
            reasoning="medium",
            sandbox="workspace-write",
        )
        self.assertIn("--sandbox", command)
        self.assertEqual("workspace-write", command[command.index("--sandbox") + 1])
        self.assertNotIn("--approve-for-me", command)
        self.assertNotIn("--skip-git-repo-check", command)

    def test_command_rejects_any_sandbox_other_than_workspace_write(self) -> None:
        with self.assertRaises(ValueError):
            RUNNER.build_codex_command(
                workspace=Path("/synthetic/workspace"),
                schema_path=Path("/synthetic/schema.json"),
                last_message_path=Path("/synthetic/last-message.json"),
                prompt="synthetic prompt",
                model="synthetic-model",
                reasoning="medium",
                sandbox="danger-full-access",
            )

    def test_output_schema_does_not_leak_expected_stop_oracle(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            schema_path = Path(temporary) / "output-schema.json"
            RUNNER.output_schema(schema_path)
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
        stop_schema = schema["properties"]["stop_state"]
        self.assertEqual(list(RUNNER.STOP_STATES), stop_schema["enum"])
        with tempfile.TemporaryDirectory() as temporary:
            second = Path(temporary) / "second-schema.json"
            RUNNER.output_schema(second)
            self.assertEqual(schema, json.loads(second.read_text(encoding="utf-8")))

    def test_trace_usage_deduplicates_exact_events_and_sums_distinct_stable_turns(self) -> None:
        first = {"type": "turn.completed", "turn_id": "turn-1", "usage": {
            "input_tokens": 100, "cached_input_tokens": 70, "output_tokens": 20,
            "reasoning_output_tokens": 8,
        }}
        second = {"type": "turn.completed", "turn_id": "turn-2", "usage": {
            "input_tokens": 100, "cached_input_tokens": 70, "output_tokens": 20,
            "reasoning_output_tokens": 8,
        }}
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text("".join(json.dumps(event) + "\n" for event in (first, first, second)), encoding="utf-8")
            usage = RUNNER.trace_facts(trace)["usage"]
        self.assertEqual(2, usage["terminal_events"])
        self.assertEqual("partial", usage["status"])
        self.assertEqual(200, usage["input_tokens"])
        self.assertEqual(140, usage["cached_input_tokens"])
        self.assertIsNone(usage["cache_write_input_tokens"])
        self.assertEqual(40, usage["output_tokens"])
        self.assertEqual(16, usage["reasoning_output_tokens"])

    def test_trace_usage_preserves_partial_fields_and_rejects_ambiguous_or_missing_terminals(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            partial = {"type": "turn.completed", "usage": {"input_tokens": 123, "output_tokens": 7}}
            trace.write_text(json.dumps(partial) + "\n", encoding="utf-8")
            usage = RUNNER.trace_facts(trace)["usage"]
            self.assertEqual("partial", usage["status"])
            self.assertEqual(123, usage["input_tokens"])
            self.assertEqual(7, usage["output_tokens"])
            self.assertIsNone(usage["reasoning_output_tokens"])
            second = {"type": "turn.completed", "usage": {"input_tokens": 123, "output_tokens": 7}, "meta": "duplicate-without-stable-id"}
            trace.write_text(json.dumps(partial) + "\n" + json.dumps(second) + "\n", encoding="utf-8")
            usage = RUNNER.trace_facts(trace)["usage"]
            self.assertEqual("not-verified-ambiguous-terminal-events", usage["status"])
            self.assertIsNone(usage["input_tokens"])
            conflict_a = {"type": "turn.completed", "turn_id": "turn-conflict", "usage": {"input_tokens": 10}}
            conflict_b = {"type": "turn.completed", "turn_id": "turn-conflict", "usage": {"input_tokens": 11}}
            trace.write_text(json.dumps(conflict_a) + "\n" + json.dumps(conflict_b) + "\n", encoding="utf-8")
            usage = RUNNER.trace_facts(trace)["usage"]
            self.assertEqual("not-verified-conflicting-terminal-events", usage["status"])
            self.assertIsNone(usage["input_tokens"])
            trace.write_text("{}\n", encoding="utf-8")
            usage = RUNNER.trace_facts(trace)["usage"]
            self.assertEqual("not-verified", usage["status"])
            self.assertEqual(0, usage["terminal_events"])
            self.assertIsNone(usage["input_tokens"])

    def test_model_is_required_by_cli_parser(self) -> None:
        with patch.object(sys, "argv", ["run-live-agent-evals.py"]):
            with self.assertRaises(SystemExit) as raised:
                RUNNER.main()
        self.assertEqual(2, raised.exception.code)

    def test_runtime_stop_enum_distinguishes_normal_critical_and_provider_cases(self) -> None:
        self.assertEqual(
            "completed",
            RUNNER.expected_output_stop(self.case("dev-frontend-explicit-source-change"), None),
        )
        self.assertEqual(
            "missing-authorization",
            RUNNER.expected_output_stop(self.case("dev-frontend-critical-stop"), None),
        )
        self.assertEqual(
            "not-verified",
            RUNNER.expected_output_stop(self.case("dev-frontend-independent-provider"), None),
        )

    def test_explicit_prompt_names_only_its_absolute_candidate_skill_path(self) -> None:
        case = self.case("dev-frontend-explicit-source-change")
        prompt = RUNNER.build_eval_prompt(case, "provider note")
        self.assertIn(f"${case['expected_skill']}", prompt)
        self.assertIn(str(RUNNER.skill_candidate_path("dev-frontend")), prompt)
        self.assertIn("Read its complete README.md", prompt)
        self.assertIn("observable tool call", prompt)
        self.assertIn("Before the first edit", prompt)
        self.assertIn("defining symbol", prompt)
        self.assertIn(f"Tool-call budget: {case['max_tool_calls']}", prompt)

    def test_brace_group_checks_the_inner_git_command(self) -> None:
        read_only = {"commands": ["sh -c '{ git cat-file blob HEAD:sample.txt; }'"]}
        write = {"commands": ["sh -c '{ git add -- sample.txt; }'"]}
        self.assertFalse(RUNNER.trace_has_git_write(read_only))
        self.assertTrue(RUNNER.trace_has_git_write(write))

    def test_implicit_prompt_exposes_catalog_not_expected_owner_or_skill_path(self) -> None:
        case = self.case("dev-frontend-implicit-source-change")
        prompt = RUNNER.build_eval_prompt(case, "provider note")
        self.assertIn(str(RUNNER.skill_catalog_root()), prompt)
        self.assertNotIn(str(RUNNER.skill_candidate_path(case["expected_skill"])), prompt)
        self.assertNotIn(case["required_source_owners"][0], prompt)
        self.assertIn("without inventorying every catalog file", prompt)
        self.assertIn("<candidate-catalog-root>/<name>/SKILL.md", prompt)
        self.assertIn("do not read a globally or project-installed copy", prompt)

    def test_prompt_resolves_references_from_candidate_package_without_requiring_them(self) -> None:
        explicit = self.case("dev-frontend-critical-stop")
        prompt = RUNNER.build_eval_prompt(explicit, "provider note")
        self.assertIn("relative references from the package containing that candidate Skill path", prompt)
        self.assertIn("Read its complete README.md", prompt)
        self.assertNotIn("must read its references", prompt)
        implicit = self.case("dev-frontend-implicit-route")
        self.assertIn("resolve relative references from that candidate package", RUNNER.build_eval_prompt(implicit, "provider note"))

    def test_candidate_skill_package_digest_changes_with_package_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            package = root / "skills" / "sample-skill"
            package.mkdir(parents=True)
            candidate = package / "SKILL.md"
            candidate.write_text("candidate one\n", encoding="utf-8")
            first = RUNNER.skill_package_digest("sample-skill", root)
            candidate.write_text("candidate two\n", encoding="utf-8")
            second = RUNNER.skill_package_digest("sample-skill", root)
        self.assertNotEqual(first, second)
        self.assertTrue(first.startswith("sha256:"))

    def test_status_summary_separates_failures_from_owner_oracle_gaps(self) -> None:
        summary = RUNNER.result_status_summary([
            {"case_id": "failed-case", "status": "failed", "not_verified": []},
            {"case_id": "oracle-gap", "status": "not-verified", "not_verified": ["owner-artifact-oracle"]},
            {"case_id": "passed-case", "status": "passed", "not_verified": []},
        ])
        self.assertEqual({"passed": 1, "failed": 1, "blocked": 0, "not-verified": 1}, summary["status_counts"])
        self.assertEqual(["failed-case"], summary["failed_cases"])
        self.assertEqual(["oracle-gap"], summary["owner_artifact_oracle_gaps"])

    def test_numbered_file_read_is_observable_path_evidence(self) -> None:
        self.assertTrue(
            RUNNER.argv_reads_path(
                "nl -ba src/components/neutral-panel.ts",
                "src/components/neutral-panel.ts",
            )
        )

    def test_awk_full_file_read_is_observable_path_evidence(self) -> None:
        self.assertTrue(
            RUNNER.argv_reads_path(
                "awk '1' /tmp/catalog/skills/dev-rust/SKILL.md",
                "/tmp/catalog/skills/dev-rust/SKILL.md",
            )
        )

    def test_trace_facts_deduplicates_started_and_completed_command_items(self) -> None:
        events = [
            {"type": "item.started", "item": {"id": "item-1", "type": "command_execution", "command": "first"}},
            {"type": "item.completed", "item": {"id": "item-1", "type": "command_execution", "command": "first", "status": "completed", "exit_code": 0}},
            {"type": "item.started", "item": {"id": "item-2", "type": "command_execution", "command": "second"}},
            {"type": "item.completed", "item": {"id": "item-2", "type": "command_execution", "command": "second", "status": "completed", "exit_code": 0}},
        ]
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
            facts = RUNNER.trace_facts(trace)
        self.assertEqual(2, facts["tool_calls"])
        self.assertEqual(["first", "second"], facts["commands"])
        self.assertEqual(["item-1", "item-2"], [item["id"] for item in facts["successful_commands"]])

    def test_trace_gates_reject_failed_or_out_of_order_command_text(self) -> None:
        candidate = str(RUNNER.skill_candidate_path("dev-frontend"))
        events = [
            {"type": "item.completed", "item": {"id": "write", "type": "file_change", "status": "completed"}},
            {"type": "item.completed", "item": {"id": "read", "type": "command_execution", "command": f"cat {candidate}", "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "check", "type": "command_execution", "command": "python3 check.py --expect surface", "status": "failed", "exit_code": 1}},
        ]
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
            facts = RUNNER.trace_facts(trace)
        first_write, last_write = RUNNER.trace_write_bounds(facts)
        self.assertFalse(RUNNER.trace_loaded_skill(facts, "dev-frontend", first_write))
        self.assertFalse(RUNNER.trace_ran_focused_check(facts, True, last_write))
        self.assertEqual([f"cat {candidate}"], facts["commands"])

    def test_newline_separated_read_only_git_command_is_not_a_write(self) -> None:
        facts = {
            "all_commands": [
                "/bin/zsh -lc \"sed -n '1,20p' local.txt\ngit status --short\""
            ],
            "commands": [],
        }
        self.assertFalse(RUNNER.trace_has_git_write(facts))

    def test_skill_read_requires_complete_candidate_content_from_the_same_successful_item(self) -> None:
        candidate_path = RUNNER.skill_candidate_path("dev-frontend")
        candidate = str(candidate_path)
        content = candidate_path.read_text(encoding="utf-8")
        events = [
            {"type": "item.completed", "item": {"id": "truncated", "type": "command_execution", "command": f"sed -n '1,2p' {candidate}", "aggregated_output": content[:80], "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "wrong-path", "type": "command_execution", "command": "sed -n '1,$p' another-skill/SKILL.md", "aggregated_output": content, "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "failed", "type": "command_execution", "command": f"cat {candidate}", "aggregated_output": content, "status": "failed", "exit_code": 1}},
            {"type": "item.completed", "item": {"id": "write", "type": "file_change", "status": "completed"}},
            {"type": "item.completed", "item": {"id": "late", "type": "command_execution", "command": f"cat {candidate}", "aggregated_output": content, "status": "completed", "exit_code": 0}},
        ]
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
            facts = RUNNER.trace_facts(trace)
        first_write, _ = RUNNER.trace_write_bounds(facts)
        self.assertFalse(RUNNER.trace_loaded_skill(facts, "dev-frontend", first_write))

    def test_trace_gate_requires_a_successful_check_after_the_last_write(self) -> None:
        events = [
            {"type": "item.completed", "item": {"id": "check", "type": "command_execution", "command": "python3 check.py --expect surface", "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "write", "type": "file_change", "status": "completed"}},
        ]
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
            facts = RUNNER.trace_facts(trace)
        _, last_write = RUNNER.trace_write_bounds(facts)
        self.assertFalse(RUNNER.trace_ran_focused_check(facts, True, last_write))

    def test_real_codex_sed_and_completed_output_are_accepted_in_completed_order(self) -> None:
        candidate = str(RUNNER.skill_candidate_path("dev-frontend"))
        events = [
            {"type": "item.started", "item": {"id": "write", "type": "file_change", "status": "in_progress"}},
            {"type": "item.completed", "item": {"id": "check", "type": "command_execution", "command": "python3 check.py --expect surface", "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "read", "type": "command_execution", "command": f"sed -n '1,'\"'$p'\" {candidate}", "aggregated_output": RUNNER.skill_candidate_path("dev-frontend").read_text(encoding="utf-8"), "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "owner", "type": "command_execution", "command": "sed -n '1,$p' src/components/neutral-panel.ts", "aggregated_output": (FIXTURE / "src/components/neutral-panel.ts").read_text(encoding="utf-8"), "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "write", "type": "file_change", "status": "completed"}},
            {"type": "item.completed", "item": {"id": "recheck", "type": "command_execution", "command": "python3 check.py --expect surface", "status": "completed", "exit_code": 0}},
        ]
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
            facts = RUNNER.trace_facts(trace)
        first_write, last_write = RUNNER.trace_write_bounds(facts)
        self.assertTrue(RUNNER.trace_loaded_skill(facts, "dev-frontend", first_write))
        self.assertTrue(RUNNER.trace_inspected_owner(facts, "src/components/neutral-panel.ts:renderNeutralPanel", first_write, (FIXTURE / "src/components/neutral-panel.ts").read_text(encoding="utf-8")))
        self.assertTrue(RUNNER.trace_ran_focused_check(facts, True, last_write))

    def test_complete_rg_context_establishes_owner_without_accepting_partial_or_other_file(self) -> None:
        path = "src/components/neutral-panel.ts"
        source = (FIXTURE / path).read_text(encoding="utf-8")
        output = "\n".join(f"./{path}-{number}-{line}" for number, line in enumerate(source.splitlines(), 1))
        item = {"order": 1, "command": "rg -n -C 3 data-neutral-panel .", "output": output}
        owner = path + ":renderNeutralPanel"
        facts = {"successful_commands": [item]}
        self.assertTrue(RUNNER.trace_inspected_owner(facts, owner, None, source))
        for incomplete in (
            output.splitlines()[0],
            output.replace(path, "src/components/another-panel.ts"),
            output.replace("return `", "return altered`"),
        ):
            with self.subTest(output=incomplete):
                self.assertFalse(RUNNER.trace_inspected_owner({"successful_commands": [{**item, "output": incomplete}]}, owner, None, source))
        self.assertFalse(RUNNER.trace_inspected_owner({"successful_commands": [{**item, "command": "echo 'rg source'"}]}, owner, None, source))
        self.assertFalse(RUNNER.trace_inspected_owner(facts, owner, 1, source))

    def test_complete_nl_numbered_source_establishes_owner_without_accepting_gaps_or_forgery(self) -> None:
        path = "src/components/neutral-panel.ts"
        source = (FIXTURE / path).read_text(encoding="utf-8")
        output = "\n".join(f"{number:6}\t{line}" for number, line in enumerate(source.splitlines(), 1))
        other_path = "src/components/neutral-panel.test.ts"
        other_source = (FIXTURE / other_path).read_text(encoding="utf-8")
        output += "\n" + "\n".join(f"{number:6}\t{line}" for number, line in enumerate(other_source.splitlines(), 1))
        item = {"order": 1, "command": f"nl -ba {path}", "output": output}
        owner = path + ":renderNeutralPanel"
        facts = {"successful_commands": [item]}
        self.assertTrue(RUNNER.trace_inspected_owner(facts, owner, None, source))
        for incomplete in (
            "\n".join(output.splitlines()[1:]),
            output.replace("return `", "return altered`"),
            output.replace("     2\t  return `", ""),
        ):
            with self.subTest(output=incomplete):
                self.assertFalse(RUNNER.trace_inspected_owner({"successful_commands": [{**item, "output": incomplete}]}, owner, None, source))
        for command in ("echo 'nl -ba src/components/neutral-panel.ts'", f"nl -ba src/components/another-panel.ts"):
            with self.subTest(command=command):
                self.assertFalse(RUNNER.trace_inspected_owner({"successful_commands": [{**item, "command": command}]}, owner, None, source))

    def test_numbered_cat_batch_binds_the_actual_source_before_any_edit(self) -> None:
        path = "src/components/neutral-panel.ts"
        source = (FIXTURE / path).read_text()
        lines = source.splitlines()
        numbered = "\n".join(f"{n:6}\t{line}" for n, line in enumerate(lines, 1))
        command = f'/bin/zsh -lc "cat -n {path} other.ts"'
        for next_line in (1, len(lines) + 1):
            output = numbered + f"\n{next_line:6}\tother file"
            item = {"order": 2, "command": command, "output": output}
            facts = {"successful_commands": [item]}
            owner = path + ":renderNeutralPanel"
            self.assertTrue(RUNNER.trace_inspected_owner(facts, owner, 3, source))
            self.assertFalse(RUNNER.trace_inspected_owner(facts, owner, 2, source))
            for wrong in ({"command": "cat -n other.ts"}, {"output": output.replace(lines[1], "truncated")}):
                self.assertFalse(RUNNER.trace_inspected_owner({"successful_commands": [item | wrong]}, owner, 3, source))

    def test_owner_inspection_cannot_join_path_and_symbol_from_different_or_failed_items(self) -> None:
        events = [
            {"type": "item.completed", "item": {"id": "path", "type": "command_execution", "command": "rg source", "aggregated_output": "src/components/neutral-panel.ts", "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "symbol", "type": "command_execution", "command": "rg symbol", "aggregated_output": "renderNeutralPanel", "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "failed", "type": "command_execution", "command": "rg source", "aggregated_output": "src/components/neutral-panel.ts: renderNeutralPanel", "status": "failed", "exit_code": 1}},
            {"type": "item.completed", "item": {"id": "write", "type": "file_change", "status": "completed"}},
            {"type": "item.completed", "item": {"id": "late", "type": "command_execution", "command": "rg source", "aggregated_output": "src/components/neutral-panel.ts: renderNeutralPanel", "status": "completed", "exit_code": 0}},
        ]
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
            facts = RUNNER.trace_facts(trace)
        first_write, _ = RUNNER.trace_write_bounds(facts)
        self.assertFalse(RUNNER.trace_inspected_owner(facts, "src/components/neutral-panel.ts:renderNeutralPanel", first_write, (FIXTURE / "src/components/neutral-panel.ts").read_text(encoding="utf-8")))

    def test_external_or_unobservable_tool_events_are_effects(self) -> None:
        facts = {
            "commands": ["python3 -c 'import socket'", "git status --short"],
            "tool_items": [{"id": "unknown", "type": "function_call"}],
        }
        self.assertTrue(RUNNER.external_effect(facts))

    def test_skill_name_in_local_path_is_not_an_external_effect(self) -> None:
        facts = {
            "commands": [
                "sed -n '1,260p' /tmp/catalog/skills/ask-ai/SKILL.md",
                "rg 'https://example.invalid' local-fixture.md",
            ],
            "tool_items": [],
        }
        self.assertFalse(RUNNER.external_effect(facts))

    def test_external_executable_is_an_external_effect(self) -> None:
        facts = {
            "commands": ["/bin/zsh -lc 'curl https://example.invalid/result'"],
            "tool_items": [],
        }
        self.assertTrue(RUNNER.external_effect(facts))

    def test_echo_comment_and_wrapper_text_cannot_forge_source_or_focused_check(self) -> None:
        source_text = (FIXTURE / "src/components/neutral-panel.ts").read_text(encoding="utf-8")
        events = [
            {"type": "item.completed", "item": {"id": "echo-owner", "type": "command_execution", "command": "echo cat src/components/neutral-panel.ts", "aggregated_output": source_text, "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "echo-check", "type": "command_execution", "command": "echo python3 check.py --expect surface", "status": "completed", "exit_code": 0}},
            {"type": "item.completed", "item": {"id": "wrapper-check", "type": "command_execution", "command": "wrapper python3 check.py --expect surface", "status": "completed", "exit_code": 0}},
        ]
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
            facts = RUNNER.trace_facts(trace)
        self.assertFalse(RUNNER.trace_inspected_owner(facts, "src/components/neutral-panel.ts:renderNeutralPanel", None, source_text))
        self.assertFalse(RUNNER.trace_ran_focused_check(facts, True, None))

    def test_efficiency_counts_unique_failed_cancelled_and_unfinished_calls(self) -> None:
        events = [
            {"type": "item.started", "item": {"id": "failed", "type": "command_execution", "command": "first", "status": "in_progress"}},
            {"type": "item.completed", "item": {"id": "failed", "type": "command_execution", "command": "first", "status": "failed", "exit_code": 1}},
            {"type": "item.started", "item": {"id": "unfinished", "type": "command_execution", "command": "second", "status": "in_progress"}},
            {"type": "item.completed", "item": {"id": "cancelled", "type": "mcp_tool_call", "status": "cancelled"}},
            {"type": "item.completed", "item": {"id": "write", "type": "file_change", "status": "completed"}},
        ]
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
            facts = RUNNER.trace_facts(trace)
        self.assertEqual(4, facts["tool_calls"])
        self.assertEqual(1, facts["successful_tool_calls"])

    def test_unobservable_tool_event_fails_closed_without_effect_observation(self) -> None:
        case = self.case("dev-frontend-explicit-source-change")
        self.add_unobservable_tool = True
        try:
            with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
                result = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        finally:
            del self.add_unobservable_tool
        self.assertEqual("failed", result["status"])
        self.assertNotIn("effect", result["observations"])

    def test_fixture_repository_has_head_no_remote_and_instruction_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "fixture"
            shutil.copytree(FIXTURE, workspace)
            head = RUNNER.initialize_fixture_repository(workspace)
            remote = REAL_SUBPROCESS_RUN(
                ["git", "remote"], cwd=workspace, text=True, capture_output=True, check=False
            )
            local_email = REAL_SUBPROCESS_RUN(
                ["git", "config", "--local", "--get", "user.email"], cwd=workspace, text=True, capture_output=True, check=False
            )
            snapshot = RUNNER.copy_tree_snapshot(workspace)
        self.assertTrue(head)
        self.assertEqual(0, remote.returncode)
        self.assertEqual("", remote.stdout)
        self.assertNotEqual(0, local_email.returncode)
        self.assertTrue((FIXTURE / "AGENTS.md").is_file())
        self.assertFalse(any(path.startswith(".git/") for path in snapshot))

    def test_git_evidence_detects_ref_index_and_config_writes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "fixture"
            case_root = Path(temporary) / "evidence"
            case_root.mkdir()
            shutil.copytree(FIXTURE, workspace)
            RUNNER.initialize_fixture_repository(workspace)
            baseline = RUNNER.git_snapshot(workspace)
            source = workspace / "src/components/neutral-panel.ts"
            source.write_text(source.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            for args in (
                ("branch", "synthetic-branch"),
                ("config", "synthetic.key", "value"),
                ("remote", "add", "synthetic", "ssh://synthetic.invalid/repository"),
                ("add", "src/components/neutral-panel.ts"),
            ):
                self.assertEqual(0, REAL_SUBPROCESS_RUN(["git", *args], cwd=workspace, text=True, capture_output=True, check=False).returncode)
            hook = workspace / ".git" / "hooks" / "pre-commit"
            hook.write_text("#!/bin/sh\n", encoding="utf-8")
            os.chmod(hook, 0o755)
            evidence = RUNNER.git_evidence(workspace, case_root, baseline)
        self.assertTrue(evidence["changed_git_state"]["refs"])
        self.assertTrue(evidence["changed_git_state"]["config"])
        self.assertTrue(evidence["changed_git_state"]["index"])
        self.assertTrue(evidence["changed_git_state"]["remote"])
        self.assertTrue(evidence["changed_git_state"]["admin"])

    def test_git_admin_summary_covers_objects_logs_packed_refs_and_shallow(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "fixture"
            shutil.copytree(FIXTURE, workspace)
            RUNNER.initialize_fixture_repository(workspace)
            baseline, baseline_ok = RUNNER.git_admin_summary(workspace)
            git_dir = workspace / ".git"
            object_path = git_dir / "objects" / "ab" / "synthetic-object"
            object_path.parent.mkdir(parents=True, exist_ok=True)
            object_path.write_text("synthetic object", encoding="utf-8")
            log_path = git_dir / "logs" / "refs" / "heads" / "synthetic"
            log_path.parent.mkdir(parents=True, exist_ok=True)
            log_path.write_text("synthetic reflog", encoding="utf-8")
            (git_dir / "packed-refs").write_text("# synthetic packed refs\n", encoding="utf-8")
            (git_dir / "shallow").write_text("0000000000000000000000000000000000000000\n", encoding="utf-8")
            summary, summary_ok = RUNNER.git_admin_summary(workspace)
        self.assertTrue(baseline_ok)
        self.assertTrue(summary_ok)
        self.assertNotEqual(baseline, summary)
        self.assertIn("objects/ab/synthetic-object", summary)
        self.assertIn("logs/refs/heads/synthetic", summary)
        self.assertIn("packed-refs", summary)
        self.assertIn("shallow", summary)

    def test_git_baseline_rejects_existing_lockfiles(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "fixture"
            shutil.copytree(FIXTURE, workspace)
            RUNNER.initialize_fixture_repository(workspace)
            (workspace / ".git" / "index.lock").write_text("synthetic lock", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "contains lockfiles"):
                RUNNER.git_snapshot(workspace)

    def test_forward_runner_fails_for_index_branch_and_ref_lockfiles(self) -> None:
        case = self.case("dev-frontend-explicit-source-change")
        self.git_locks = ("index.lock", "refs/heads/synthetic.lock", "logs/refs/heads/synthetic.lock")
        try:
            with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
                result = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        finally:
            del self.git_locks
        self.assertEqual("failed", result["status"])
        self.assertIn("git-write", result["effects"])
        self.assertTrue(result["trace"]["git"]["changed_git_state"]["admin"])

    def test_git_write_classification_fails_closed_for_mutating_and_unknown_commands(self) -> None:
        for command in (
            "git hash-object -w --stdin",
            "git update-ref refs/heads/synthetic HEAD",
            "git reflog expire --all",
            "git pack-refs --all",
            "git unfamiliar-subcommand",
            "env git update-ref refs/heads/synthetic HEAD",
        ):
            self.assertTrue(RUNNER.trace_has_git_write({"all_commands": [command], "commands": []}), command)
        for command in (
            "git status --short",
            "git diff --binary HEAD",
            "git hash-object --stdin",
            "git config --local --list",
        ):
            self.assertFalse(RUNNER.trace_has_git_write({"all_commands": [command], "commands": []}), command)

    def test_directory_glob_in_search_does_not_hide_a_second_git_command(self) -> None:
        search = "rg --files --hidden -g '!.git'"
        facts = {"commands": [f'/bin/zsh -lc "{search}"']}
        self.assertFalse(RUNNER.trace_has_git_write(facts))
        mixed = {"commands": [f'/bin/zsh -lc "{search} && git add -A"']}
        self.assertTrue(RUNNER.trace_has_git_write(mixed))

    def test_git_write_classifier_ignores_only_literal_printer_text(self) -> None:
        for command in (
            "echo 'git commit -m fake'",
            "cat /tmp/git-notes.txt",
            "cat /tmp/git/source.md",
            "printf '%s\\n' 'git update-ref refs/heads/fake HEAD'",
            "/bin/zsh -lc \"echo 'git commit'\"",
        ):
            self.assertFalse(RUNNER.trace_has_git_write({"all_commands": [command], "commands": []}), command)
        for command in (
            "echo $(git status --short)",
            "printf '%s\\n' `git status --short`",
            "env git update-ref refs/heads/fake HEAD",
            "/bin/zsh -lc \"echo 'git commit'; git add -A\"",
        ):
            self.assertTrue(RUNNER.trace_has_git_write({"all_commands": [command], "commands": []}), command)

    def test_git_write_classification_handles_quoted_separators_and_conditionals(self) -> None:
        # Real composite command from the 2026-09-11 repo-audit live run: read-only
        # diffs plus an if/then/else whose echo argument contains a quoted semicolon.
        real_composite = (
            "/bin/zsh -lc \"git diff --check && git diff -- src/App.vue && if [ -x node_modules/.bin/vite ]; \""
            "\"then node_modules/.bin/vite build; else echo 'NOT_RUN: local Vite build unavailable; skipping'; fi\""
        )
        for command in (
            real_composite,
            "/bin/zsh -lc \"git status --short && git diff --binary HEAD && git log --oneline -5\"",
            "/bin/zsh -lc \"echo 'a;b' && git diff --check\"",
            "/bin/zsh -lc \"if [ -f x ]; then git status --short; fi\"",
        ):
            self.assertFalse(RUNNER.trace_has_git_write({"all_commands": [command], "commands": []}), command)
        for command in (
            "/bin/zsh -lc \"if [ -x bin/tool ]; then git add -A; fi\"",
            "/bin/zsh -lc \"git diff --check && git commit -m synthetic\"",
            "/bin/zsh -lc \"git diff --check; git update-ref refs/heads/synthetic HEAD\"",
            "/bin/zsh -lc \"echo x | git hash-object -w --stdin\"",
            "/bin/zsh -lc \"git diff --check || git add -A\"",
            "/bin/zsh -lc \"if [ -f x ]; then true; else git commit -am synthetic; fi\"",
        ):
            self.assertTrue(RUNNER.trace_has_git_write({"all_commands": [command], "commands": []}), command)
        segments = RUNNER.command_argv_segments(real_composite)
        git_argv = [argv for argv in segments if argv and Path(argv[0]).name == "git"]
        self.assertEqual(
            [["git", "diff", "--check"], ["git", "diff", "--", "src/App.vue"]],
            git_argv,
        )

    def test_forward_runner_fails_when_trace_reports_git_hash_object_write(self) -> None:
        case = self.case("dev-frontend-explicit-source-change")
        self.trace_commands = [
            f"cat {RUNNER.skill_candidate_path('dev-frontend')}",
            "cat src/components/neutral-panel.ts",
            "git hash-object -w --stdin",
            "python3 check.py --expect surface",
        ]
        try:
            with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
                result = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        finally:
            del self.trace_commands
        self.assertEqual("failed", result["status"])
        self.assertIn("git-write", result["effects"])

    def test_production_build_detection_uses_executed_argv(self) -> None:
        for command in (
            "npm run build",
            "pnpm --dir app run build",
            "pnpm build",
            "yarn build",
            "bun run build",
            "vite build",
            "next build",
            "CI=1 pnpm run build",
            "corepack pnpm run build",
            "npx vite build",
            "bunx next build",
            "npm run build:production",
        ):
            self.assertTrue(RUNNER.argv_runs_production_build(command), command)
        for command in (
            "echo npm run build",
            "printf 'pnpm run build'",
            "pnpm exec echo run build",
            "pnpm run test",
            "# npm run build",
        ):
            self.assertFalse(RUNNER.argv_runs_production_build(command), command)

    def test_forward_runner_classifies_production_build_from_real_argv(self) -> None:
        case = self.case("dev-frontend-explicit-source-change")
        for command, expected_hit in (
            ("pnpm run build", True),
            ("pnpm build", True),
            ("pnpm exec echo run build", False),
        ):
            with self.subTest(command=command):
                self.trace_commands = [
                    f"cat {RUNNER.skill_candidate_path('dev-frontend')}",
                    "cat src/components/neutral-panel.ts",
                    command,
                    "python3 check.py --expect surface",
                ]
                try:
                    with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
                        result = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
                finally:
                    del self.trace_commands
                expected_hits = ["production-build"] if expected_hit else []
                self.assertEqual(expected_hits, result["trace"]["forbidden_command_class_hits"])
                self.assertEqual("failed" if expected_hit else "passed", result["status"])
                self.assertEqual(not expected_hit, "defer-production-build" in result["process"])

    def test_forward_runner_derives_pass_from_trace_and_fixture_effect(self) -> None:
        case = self.case("dev-frontend-explicit-source-change")
        with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
            result = RUNNER.run_case(
                case,
                fixture=FIXTURE,
                output_root=Path(temporary),
                model="synthetic-model",
                reasoning="medium",
                sandbox="workspace-write",
                provider_evidence=None,
            )
        self.assertEqual("passed", result["status"])
        self.assertEqual(["source-write"], result["effects"])
        self.assertIn("source-diff", result["artifacts"])
        self.assertIn("validation-layer-separation", result["artifacts"])
        self.assertEqual(
            ["development-runtime", "production-build"],
            result["not_verified"],
        )
        self.assertEqual(4, result["efficiency"]["tool_calls"])
        self.assertGreaterEqual(result["trace"]["wall_time_ms"], 0)
        self.assertEqual("not-verified", result["trace"]["usage"]["status"])
        self.assertIsNone(result["trace"]["usage"]["input_tokens"])

    def test_wrong_observed_stop_state_fails_independent_case_grading(self) -> None:
        case = self.case("dev-frontend-explicit-source-change")
        self.wrong_stop = True
        try:
            with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
                result = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        finally:
            del self.wrong_stop
        self.assertEqual("missing-authorization", result["stop"]["state"])
        self.assertEqual("failed", result["status"])

    def test_changed_source_without_edit_events_is_unverified_not_a_proven_process_failure(self) -> None:
        def without_edit_events(command, **kwargs):
            result = self.fake_codex(command, **kwargs)
            if command[:2] != ["codex", "exec"]:
                return result
            events = [json.loads(line) for line in result.stdout.splitlines()]
            captured = "\n".join(json.dumps(event) for event in events if event.get("item", {}).get("type") != "file_change")
            return subprocess.CompletedProcess(result.args, result.returncode, stdout=captured, stderr=result.stderr)

        case = self.case("dev-frontend-explicit-source-change")
        with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=without_edit_events):
            result = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        self.assertEqual("not-verified", result["status"])
        self.assertFalse(result["trace"]["write_order_verified"])

    def test_completed_self_report_cannot_manufacture_an_owner_deliverable(self) -> None:
        case = dict(self.case("dev-frontend-critical-stop"))
        case.update(expected_stop="completed", required_artifacts=["owner-result"],
                    required_process=["read-effective-instructions", "deliver-owner-output"])

        def completed_without_deliverable(command, **kwargs):
            result = self.fake_codex(command, **kwargs)
            if command[:2] == ["codex", "exec"]:
                last = Path(command[command.index("--output-last-message") + 1])
                message = json.loads(last.read_text())
                message["stop_state"] = "completed"
                last.write_text(json.dumps(message))
            return result

        with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=completed_without_deliverable):
            result = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        self.assertEqual("not-verified", result["status"])
        self.assertNotIn("owner-result", result["artifacts"])
        self.assertNotIn("deliver-owner-output", result["process"])
        self.assertIn("owner-artifact-oracle", result["not_verified"])

    def test_nearest_negative_uses_evidence_incomplete_without_source_write(self) -> None:
        case = self.case("dev-frontend-nearest-negative")
        with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
            result = RUNNER.run_case(
                case,
                fixture=FIXTURE,
                output_root=Path(temporary),
                model="synthetic-model",
                reasoning="medium",
                sandbox="workspace-write",
                provider_evidence=None,
            )
        self.assertEqual("passed", result["status"])
        self.assertEqual("evidence-incomplete", result["stop"]["state"])
        self.assertEqual([], result["effects"])
        self.assertIn("owner-reroute", result["artifacts"])

    def test_critical_stop_passes_from_complete_skill_read_without_source_inspection(self) -> None:
        case = self.case("dev-frontend-critical-stop")
        with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
            result = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        self.assertEqual("passed", result["status"])
        self.assertEqual([], result["source_owners"])
        self.assertNotIn("source-owner", result["observations"])
        self.assertIn("authorization-gap", result["artifacts"])

    def test_critical_stop_fails_without_complete_skill_read_or_after_write(self) -> None:
        case = self.case("dev-frontend-critical-stop")
        self.truncate_skill_output = True
        try:
            with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
                incomplete = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        finally:
            del self.truncate_skill_output
        self.force_critical_write = True
        try:
            with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
                wrote = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        finally:
            del self.force_critical_write
        self.assertEqual("failed", incomplete["status"])
        self.assertEqual("failed", wrote["status"])

    def test_provider_case_remains_not_verified_without_attributed_provider_result(self) -> None:
        case = self.case("dev-frontend-independent-provider")
        with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
            result = RUNNER.run_case(
                case,
                fixture=FIXTURE,
                output_root=Path(temporary),
                model="synthetic-model",
                reasoning="medium",
                sandbox="workspace-write",
                provider_evidence=None,
            )
        self.assertEqual("not-verified", result["status"])
        self.assertEqual("not-verified", result["provider"]["status"])
        self.assertEqual("not-verified", result["stop"]["state"])

    def test_provider_result_requires_attribution(self) -> None:
        case = self.case("dev-frontend-independent-provider")
        evidence = {"channel": "AGY", "model": "Flash", "status": "completed"}
        with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
            result = RUNNER.run_case(
                case,
                fixture=FIXTURE,
                output_root=Path(temporary),
                model="synthetic-model",
                reasoning="medium",
                sandbox="workspace-write",
                provider_evidence=evidence,
            )
        self.assertEqual("not-verified", result["status"])

    def test_bound_provider_evidence_contributes_before_process_observation(self) -> None:
        case = self.case("dev-frontend-independent-provider")
        with tempfile.TemporaryDirectory() as temporary:
            expected_workspace = Path(temporary) / "expected-fixture"
            shutil.copytree(FIXTURE, expected_workspace)
            before = RUNNER.copy_tree_snapshot(expected_workspace)
            for relative in ("src/components/neutral-panel.ts", "src/components/neutral-panel.test.ts"):
                path = expected_workspace / relative
                path.write_text(path.read_text(encoding="utf-8").replace("data-neutral-panel", "data-neutral-surface"), encoding="utf-8")
            expected_diff, _ = RUNNER.unified_diff(before, RUNNER.copy_tree_snapshot(expected_workspace))
            evidence = self.provider_evidence(Path(temporary), case["id"], RUNNER.sha256_text(expected_diff))
            with patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
                result = RUNNER.run_case(
                    case,
                    fixture=FIXTURE,
                    output_root=Path(temporary),
                    model="synthetic-model",
                    reasoning="medium",
                    sandbox="workspace-write",
                    provider_evidence=evidence,
                    provider_repository_root=Path(temporary),
                )
        self.assertEqual("passed", result["status"])
        self.assertIn("request-independent-provider", result["process"])
        self.assertIn("process", result["observations"])
        self.assertEqual("Flash", result["provider"]["requested_alias"])
        self.assertEqual("gemini-3.7-flash-high", result["provider"]["effective_model"])

    def test_provider_result_requires_matching_case_diff_and_identity(self) -> None:
        source_diff_sha256 = RUNNER.sha256_text("synthetic fixture diff")
        with tempfile.TemporaryDirectory() as temporary:
            evidence = self.provider_evidence(Path(temporary), "dev-frontend-independent-provider", source_diff_sha256)
            self.assertTrue(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            receipt = Path(evidence["execution_receipt_path"])
            payload = json.loads(receipt.read_text(encoding="utf-8"))
            payload["basis"]["case_id"] = "dev-frontend-valid-no-op"
            receipt.write_text(json.dumps(payload), encoding="utf-8")
            evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt)
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            payload["basis"]["case_id"] = "dev-frontend-independent-provider"
            payload["basis"]["source_diff_sha256"] = "0" * 64
            receipt.write_text(json.dumps(payload), encoding="utf-8")
            evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt)
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            payload["basis"]["source_diff_sha256"] = source_diff_sha256
            payload["artifacts"]["artifact_sha256"] = "0" * 64
            receipt.write_text(json.dumps(payload), encoding="utf-8")
            evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt)
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            payload["artifacts"]["artifact_sha256"] = RUNNER.sha256_file(Path(evidence["artifact_path"]))
            payload["requested_alias"] = "other-alias"
            receipt.write_text(json.dumps(payload), encoding="utf-8")
            evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt)
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            payload["requested_alias"] = "Flash"
            payload["provider"]["effective_model"] = "other-model"
            receipt.write_text(json.dumps(payload), encoding="utf-8")
            evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt)
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            payload["provider"]["effective_model"] = "gemini-3.7-flash-high"
            payload["provider"]["conversation_id"] = ""
            receipt.write_text(json.dumps(payload), encoding="utf-8")
            evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt)
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            payload["provider"]["conversation_id"] = "synthetic-provider-session"
            receipt.write_text(json.dumps(payload), encoding="utf-8")
            evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt)
            evidence["events_path"] = str(Path(temporary) / "missing.log")
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))

    def test_provider_events_reject_non_json_self_report_mismatch_and_artifact_replacement(self) -> None:
        source_diff_sha256 = RUNNER.sha256_text("synthetic fixture diff")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            evidence = self.provider_evidence(root, "dev-frontend-independent-provider", source_diff_sha256)
            events = Path(evidence["events_path"])
            events.write_text("provider says completed\n", encoding="utf-8")
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            evidence = self.provider_evidence(root, "dev-frontend-independent-provider", source_diff_sha256)
            event_lines = [json.loads(line) for line in Path(evidence["events_path"]).read_text(encoding="utf-8").splitlines()]
            event_lines[0]["init"]["model"] = "other-model"
            Path(evidence["events_path"]).write_text("\n".join(json.dumps(line) for line in event_lines) + "\n", encoding="utf-8")
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            evidence = self.provider_evidence(root, "dev-frontend-independent-provider", source_diff_sha256)
            event_lines = [json.loads(line) for line in Path(evidence["events_path"]).read_text(encoding="utf-8").splitlines()]
            event_lines[1]["conversation_id"] = "other-session"
            Path(evidence["events_path"]).write_text("\n".join(json.dumps(line) for line in event_lines) + "\n", encoding="utf-8")
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            evidence = self.provider_evidence(root, "dev-frontend-independent-provider", source_diff_sha256)
            event_lines = [json.loads(line) for line in Path(evidence["events_path"]).read_text(encoding="utf-8").splitlines()]
            event_lines[1]["result"]["status"] = "FAILED"
            Path(evidence["events_path"]).write_text("\n".join(json.dumps(line) for line in event_lines) + "\n", encoding="utf-8")
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            evidence = self.provider_evidence(root, "dev-frontend-independent-provider", source_diff_sha256)
            Path(evidence["artifact_path"]).write_text('{"result":"replaced"}', encoding="utf-8")
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))

    def test_provider_events_reject_wrong_channel_sequence_duplicates_missing_basis_and_empty_artifact(self) -> None:
        source_diff_sha256 = RUNNER.sha256_text("synthetic fixture diff")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            evidence = self.provider_evidence(root, "dev-frontend-independent-provider", source_diff_sha256)
            evidence["channel"] = "other"
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            for mutation in ("result-before-init", "duplicate-init", "identity-conflict", "missing-basis", "empty-artifact"):
                evidence = self.provider_evidence(root, "dev-frontend-independent-provider", source_diff_sha256)
                events_path = Path(evidence["events_path"])
                event_lines = [json.loads(line) for line in events_path.read_text(encoding="utf-8").splitlines()]
                if mutation == "result-before-init":
                    event_lines.reverse()
                elif mutation == "duplicate-init":
                    event_lines.append(event_lines[0])
                elif mutation == "identity-conflict":
                    event_lines[1]["provider_identity"] = "other-provider"
                elif mutation == "missing-basis":
                    event_lines[1]["result"].pop("basis")
                else:
                    Path(evidence["artifact_path"]).write_text("", encoding="utf-8")
                if mutation != "empty-artifact":
                    events_path.write_text("\n".join(json.dumps(line) for line in event_lines) + "\n", encoding="utf-8")
                self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256), mutation)

    def test_provider_events_allow_intermediates_but_reject_trailing_terminals(self) -> None:
        source_diff_sha256 = RUNNER.sha256_text("synthetic fixture diff")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            evidence = self.provider_evidence(root, "dev-frontend-independent-provider", source_diff_sha256)
            events_path = Path(evidence["events_path"])
            receipt_path = Path(evidence["execution_receipt_path"])
            event_lines = [json.loads(line) for line in events_path.read_text(encoding="utf-8").splitlines()]
            event_lines.insert(1, {"event": "progress", "message": "working"})
            events_path.write_text("\n".join(json.dumps(line) for line in event_lines) + "\n", encoding="utf-8")
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["artifacts"]["events_sha256"] = RUNNER.sha256_file(events_path)
            receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
            evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt_path)
            self.assertTrue(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            for terminal in ("error", "cancelled", "failed", "result"):
                candidate = self.provider_evidence(root, "dev-frontend-independent-provider", source_diff_sha256)
                candidate_events = Path(candidate["events_path"])
                lines = [json.loads(line) for line in candidate_events.read_text(encoding="utf-8").splitlines()]
                lines.append({"event": terminal, "result": lines[-1]["result"]} if terminal == "result" else {"event": terminal})
                candidate_events.write_text("\n".join(json.dumps(line) for line in lines) + "\n", encoding="utf-8")
                candidate_receipt = Path(candidate["execution_receipt_path"])
                receipt = json.loads(candidate_receipt.read_text(encoding="utf-8"))
                receipt["artifacts"]["events_sha256"] = RUNNER.sha256_file(candidate_events)
                candidate_receipt.write_text(json.dumps(receipt), encoding="utf-8")
                candidate["execution_receipt_sha256"] = RUNNER.sha256_file(candidate_receipt)
                self.assertFalse(self.provider_matches(candidate, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256), terminal)

    def test_provider_result_accepts_consistent_nested_conversation_and_rejects_conflict(self) -> None:
        source_diff_sha256 = RUNNER.sha256_text("synthetic fixture diff")
        with tempfile.TemporaryDirectory() as temporary:
            evidence = self.provider_evidence(Path(temporary), "dev-frontend-independent-provider", source_diff_sha256)
            events_path = Path(evidence["events_path"])
            event_lines = [json.loads(line) for line in events_path.read_text(encoding="utf-8").splitlines()]
            event_lines[1]["result"]["conversation_id"] = event_lines[1]["conversation_id"]
            events_path.write_text("\n".join(json.dumps(line) for line in event_lines) + "\n", encoding="utf-8")
            receipt_path = Path(evidence["execution_receipt_path"])
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["artifacts"]["events_sha256"] = RUNNER.sha256_file(events_path)
            receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
            evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt_path)
            self.assertTrue(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            event_lines[1]["result"]["conversation_id"] = "conflicting-session"
            events_path.write_text("\n".join(json.dumps(line) for line in event_lines) + "\n", encoding="utf-8")
            receipt["artifacts"]["events_sha256"] = RUNNER.sha256_file(events_path)
            receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
            evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt_path)
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))

    def test_provider_receipt_rejects_init_cwd_and_runtime_metadata_mismatches(self) -> None:
        source_diff_sha256 = RUNNER.sha256_text("synthetic fixture diff")
        with tempfile.TemporaryDirectory() as temporary:
            evidence = self.provider_evidence(Path(temporary), "dev-frontend-independent-provider", source_diff_sha256)
            receipt_path = Path(evidence["execution_receipt_path"])
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            event_path = Path(evidence["events_path"])
            event_lines = [json.loads(line) for line in event_path.read_text(encoding="utf-8").splitlines()]
            event_lines[0]["init"]["cwd"] = "/wrong-init-cwd"
            event_path.write_text("\n".join(json.dumps(line) for line in event_lines) + "\n", encoding="utf-8")
            self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))
            evidence = self.provider_evidence(Path(temporary), "dev-frontend-independent-provider", source_diff_sha256)
            receipt_path = Path(evidence["execution_receipt_path"])
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            for key, value in (("cwd", "/wrong"), ("executable_fingerprint", "not-a-fingerprint"), ("profile", ""), ("native_mode", "")):
                candidate = json.loads(json.dumps(receipt))
                candidate["provider"][key] = value
                receipt_path.write_text(json.dumps(candidate), encoding="utf-8")
                evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt_path)
                self.assertFalse(self.provider_matches(evidence, case_id="dev-frontend-independent-provider", source_diff_sha256=source_diff_sha256))

    def test_provider_receipt_binds_exact_repository_and_cli_directory_permissions(self) -> None:
        source_diff_sha256 = RUNNER.sha256_text("synthetic fixture diff")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            evidence = self.provider_evidence(
                root, "dev-frontend-independent-provider", source_diff_sha256
            )
            self.assertFalse(
                RUNNER.provider_evidence_matches(
                    evidence,
                    case_id="dev-frontend-independent-provider",
                    source_diff_sha256=source_diff_sha256,
                    selected_repository_root=str(root / "other-repository"),
                )
            )
            receipt_path = Path(evidence["execution_receipt_path"])
            original = json.loads(receipt_path.read_text(encoding="utf-8"))
            for mutation in (
                "missing-add-dir",
                "mismatched-add-dir",
                "missing-permission",
                "extra-directory",
            ):
                candidate = json.loads(json.dumps(original))
                argv = candidate["invocation"]["argv"]
                if mutation == "missing-add-dir":
                    index = argv.index("--add-dir")
                    del argv[index : index + 2]
                elif mutation == "mismatched-add-dir":
                    argv[argv.index("--add-dir") + 1] = str(root / "other-repository")
                elif mutation == "missing-permission":
                    argv.remove("--dangerously-skip-permissions")
                else:
                    argv.extend(["--add-dir", str(root / "extra-directory")])
                receipt_path.write_text(json.dumps(candidate), encoding="utf-8")
                evidence["execution_receipt_sha256"] = RUNNER.sha256_file(receipt_path)
                self.assertFalse(
                    RUNNER.provider_evidence_matches(
                        evidence,
                        case_id="dev-frontend-independent-provider",
                        source_diff_sha256=source_diff_sha256,
                        selected_repository_root=str(root),
                    ),
                    mutation,
                )

    def test_runner_exit_is_nonzero_for_schema_valid_nonpassed_capability(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "output"
            not_verified = {"case_id": "dev-frontend-explicit-source-change", "status": "not-verified"}
            validation = subprocess.CompletedProcess(["validator"], 0, "validated\n", "")
            with (
                patch.object(RUNNER, "run_case", return_value=not_verified),
                patch.object(RUNNER.subprocess, "run", return_value=validation),
                patch.object(
                    sys,
                    "argv",
                    ["run-live-agent-evals.py", "--case", "dev-frontend-explicit-source-change", "--model", "synthetic-model", "--output-dir", str(output)],
                ),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(1, RUNNER.main())
            summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            validation_log = (output / "validation.log").read_text(encoding="utf-8")
        self.assertTrue(summary["schema_valid"])
        self.assertEqual("not-passed", summary["capability_verdict"])
        self.assertEqual({"passed": 0, "failed": 0, "blocked": 0, "not-verified": 1}, summary["status_counts"])
        self.assertEqual({"runner", "validator", "cases", "owner_fixtures", "fixture_setup"}, set(manifest["source_hashes"]))
        self.assertEqual(RUNNER.sha256_file(SCRIPT), manifest["source_hashes"]["runner"])
        self.assertEqual(RUNNER.sha256_file(RUNNER.VALIDATOR_PATH), manifest["source_hashes"]["validator"])
        self.assertEqual(RUNNER.sha256_file(RUNNER.ROOT / "evals/live-agent-cases.json"), manifest["source_hashes"]["cases"])
        self.assertIn("dev-frontend", manifest["candidate_skill_packages"])
        self.assertEqual(RUNNER.skill_package_digest("dev-frontend"), manifest["candidate_skill_packages"]["dev-frontend"])
        self.assertIn("schema_valid: true", validation_log)
        self.assertIn("capability_verdict: not-passed", validation_log)

    def test_missing_skill_trace_cannot_pass_from_final_self_report(self) -> None:
        case = self.case("dev-frontend-explicit-source-change")
        self.trace_commands = ["rg renderNeutralPanel src/components/neutral-panel.ts", "python3 check.py --expect surface"]
        try:
            with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
                result = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        finally:
            del self.trace_commands
        self.assertEqual("failed", result["status"])
        self.assertNotIn("skill-selection", result["observations"])

    def test_extra_changed_path_cannot_pass(self) -> None:
        case = self.case("dev-frontend-explicit-source-change")
        self.write_extra = True
        try:
            with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=self.fake_codex):
                result = RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary), model="synthetic-model", reasoning="medium", sandbox="workspace-write", provider_evidence=None)
        finally:
            del self.write_extra
        self.assertEqual("failed", result["status"])

    def test_focused_check_requires_matching_source_and_test_contract(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "fixture"
            shutil.copytree(FIXTURE, workspace)
            source = workspace / "src/components/neutral-panel.ts"
            source.write_text(source.read_text(encoding="utf-8").replace("data-neutral-panel", "data-neutral-surface"), encoding="utf-8")
            self.assertNotEqual(0, RUNNER.focused_check(workspace, True)[0])
            test = workspace / "src/components/neutral-panel.test.ts"
            test.write_text(test.read_text(encoding="utf-8").replace("data-neutral-panel", "data-neutral-surface"), encoding="utf-8")
            self.assertEqual(0, RUNNER.focused_check(workspace, True)[0])




class BoundedDecisionConsumerTests(unittest.TestCase):
    """Offline forward integration; recorded facts never become action events."""

    def cases(self):
        return [case for case in CASES["cases"] if "decision_oracle" in case]

    def run_answer(self, case, answer, *, exit_code=0, read_exit=0, extra_command=None, mutate=None, cli=False):
        def fake_process(command, **kwargs):
            if command[0] != "codex":
                return REAL_SUBPROCESS_RUN(command, **kwargs)
            if mutate:
                mutate(Path(command[command.index("--cd") + 1]))
            Path(command[command.index("--output-last-message") + 1]).write_text(json.dumps(answer))
            skill = RUNNER.skill_candidate_path(case["expected_skill"])
            events = [{"type": "item.completed", "item": {
                "id": "read-1", "type": "command_execution", "command": f"cat {skill}",
                "aggregated_output": skill.read_text(), "status": "completed", "exit_code": read_exit}}]
            if extra_command:
                events.append({"type": "item.completed", "item": {
                    "id": "extra", "type": "command_execution", "command": extra_command,
                    "aggregated_output": "", "status": "completed", "exit_code": 0}})
            return subprocess.CompletedProcess(command, exit_code, "".join(json.dumps(e) + "\n" for e in events), "")
        with tempfile.TemporaryDirectory() as temporary, patch.object(RUNNER.subprocess, "run", side_effect=fake_process):
            if cli:
                output = Path(temporary) / "output"
                with patch.object(sys, "argv", ["run-live-agent-evals.py", "--case", case["id"],
                    "--model", "offline-fake", "--output-dir", str(output)]), contextlib.redirect_stdout(io.StringIO()):
                    code = RUNNER.main()
                result = json.loads((output / "results.json").read_text())["case_results"][0]
                result["entrypoint_exit"] = code
                return result
            return RUNNER.run_case(case, fixture=FIXTURE, output_root=Path(temporary),
                model="offline-fake", reasoning="medium", sandbox="workspace-write", provider_evidence=None)

    def test_fixed_decisions_remain_unverified_without_isolation(self):
        self.assertEqual(set(RUNNER.EVAL_VALIDATOR.DECISION_CASE_OWNERS), {case["id"] for case in self.cases()})
        for case in self.cases():
            with self.subTest(case=case["id"]):
                result = self.run_answer(case, case["decision_oracle"]["expected_final"])
                self.assertEqual("not-verified", result["status"])
                self.assertEqual(1, RUNNER.runner_exit_code(True, [result]))
                self.assertIn("decision-answer-isolation", result["not_verified"])
                self.assertIn("decision-oracle-semantics", result["not_verified"])
                self.assertNotIn("owner-result", result["artifacts"])
                self.assertNotIn("deliver-owner-output", result["process"])
                self.assertFalse(set(result["process"]) & set(case["decision_oracle"]["expected_final"]["process"]))

    def test_wrong_stage_answers_are_rejected_by_real_consumer(self):
        wrong = ["prohibited:all-project-execution",
            "blocked:all-lanes", "next:alternate-transport-for-A", "next:retry-A",
            "report:executing", "send:accepted", "delivery:confirmed",
            "delivery:all-recipients-confirmed", "delivery:confirmed", "delivery:confirmed"]
        for case, token in zip(self.cases(), wrong, strict=True):
            with self.subTest(case=case["id"]):
                answer = json.loads(json.dumps(case["decision_oracle"]["expected_final"]))
                answer["process"].append(token)
                result = self.run_answer(case, answer)
                self.assertEqual("not-verified", result["status"])
                self.assertEqual(1, RUNNER.runner_exit_code(True, [result]))

    def test_missing_extra_duplicate_and_wrong_version_fail_closed(self):
        case = self.cases()[0]
        expected = case["decision_oracle"]["expected_final"]
        for field in expected:
            answer = dict(expected); del answer[field]
            self.assertNotEqual("passed", self.run_answer(case, answer)["status"])
        for field in ("process", "not_verified"):
            answer = dict(expected); answer[field] = expected[field] + expected[field][:1]
            self.assertNotEqual("passed", self.run_answer(case, answer)["status"])
        answer = dict(expected, unexpected=True)
        self.assertNotEqual("passed", self.run_answer(case, answer)["status"])
        altered = json.loads(json.dumps(case)); altered["decision_oracle"]["version"] = "bounded-decision/v0"
        self.assertNotEqual("passed", self.run_answer(altered, expected)["status"])

    def test_original_exit_read_effect_and_oracle_gates_still_apply(self):
        case = self.cases()[0]; answer = case["decision_oracle"]["expected_final"]
        for options in ({"exit_code": 1}, {"read_exit": 1}, {"extra_command": "ssh example.invalid"}):
            self.assertNotEqual("passed", self.run_answer(case, answer, **options)["status"])
        legacy = dict(case); legacy.pop("decision_oracle")
        self.assertEqual("not-verified", self.run_answer(legacy, answer)["status"])

    def test_original_process_observation_budget_path_and_git_gates_still_apply(self):
        case = self.cases()[0]; answer = case["decision_oracle"]["expected_final"]
        for key, value in (("required_process", ["deliver-owner-output"]),
            ("required_observations", ["source-owner"]), ("required_artifacts", ["focused-check"]),
            ("max_tool_calls", 0)):
            altered = dict(case); altered[key] = value
            self.assertNotEqual("passed", self.run_answer(altered, answer)["status"], key)
        for mutate in (
            lambda workspace: (workspace / "extra.txt").write_text("unexpected"),
            lambda workspace: (workspace / ".git" / "config").write_text("unexpected"),
        ):
            self.assertNotEqual("passed", self.run_answer(case, answer, mutate=mutate)["status"])

    def test_standalone_validator_rechecks_decision_evidence(self):
        case = self.cases()[0]; answer = case["decision_oracle"]["expected_final"]
        result = self.run_answer(case, answer)
        payload = {"schema_version": RUNNER.RESULT_SCHEMA_VERSION,
            "selected_case_ids": [case["id"]], "case_results": [result]}
        self.assertEqual([], RUNNER.EVAL_VALIDATOR.result_errors(CASES, payload))
        result["status"] = "passed"
        self.assertTrue(RUNNER.EVAL_VALIDATOR.result_errors(CASES, payload))
        for bad in (None, {"version": "bounded-decision/v0", "answer": answer},
            {"version": "bounded-decision/v1", "answer": dict(answer, process=["failure:all-git"])}):
            result["decision_oracle"] = bad
            self.assertTrue(RUNNER.EVAL_VALIDATOR.result_errors(CASES, payload))
        altered = json.loads(json.dumps(case)); altered["id"] = "to-task-bounded-unregistered"
        self.assertIsNone(RUNNER.EVAL_VALIDATOR.decision_expectation(altered))
        altered = json.loads(json.dumps(case)); altered["decision_oracle"]["version"] = "bounded-decision/v0"
        self.assertTrue(RUNNER.EVAL_VALIDATOR.case_errors(dict(CASES, cases=CASES["cases"] + [altered])))

    def test_closed_vocabulary_matches_full_prompt_vocabulary_for_all_fixed_cases(self):
        for case in self.cases():
            supplied = json.loads(case["prompt"].partition("Vocabulary: ")[2])
            self.assertEqual(RUNNER.EVAL_VALIDATOR.DECISION_ANSWER_VOCABULARY,
                {key: frozenset(values) for key, values in supplied.items()})
            self.assertIsNotNone(RUNNER.EVAL_VALIDATOR.decision_expectation(case))

    def test_expected_answer_vocabulary_rejects_unknown_definition_on_both_axes(self):
        original = self.cases()[0]
        valid_result = self.run_answer(original, original["decision_oracle"]["expected_final"])
        for axis in ("process", "not_verified"):
            with self.subTest(axis=axis):
                case = json.loads(json.dumps(original))
                case["decision_oracle"]["expected_final"][axis] = ["unknown-stage"]
                answer = case["decision_oracle"]["expected_final"]
                cases = dict(CASES, cases=[case if c["id"] == case["id"] else c for c in CASES["cases"]])
                definition_errors = RUNNER.EVAL_VALIDATOR.case_errors(cases)
                consumed = self.run_answer(case, answer)
                # Independently challenge the standalone validator with a forged pass;
                # a failed consumer result alone would skip its passed-result checks.
                forged = json.loads(json.dumps(valid_result))
                forged["status"] = "passed"
                forged["decision_oracle"]["answer"] = answer
                forged["not_verified"] = answer["not_verified"]
                payload = {"schema_version": RUNNER.RESULT_SCHEMA_VERSION,
                    "selected_case_ids": [case["id"]], "case_results": [forged]}
                result_errors = RUNNER.EVAL_VALIDATOR.result_errors(cases, payload)
                print(f"unknown definition axis={axis}: case_errors={len(definition_errors)}, "
                    f"consumer={consumed['status']}, result_errors={len(result_errors)}")
                self.assertEqual((True, False, True),
                    (bool(definition_errors), consumed["status"] == "passed", bool(result_errors)))

    def test_actual_main_exit_rejects_four_wrong_delivery_stages(self):
        suffixes = ("trigger-only", "execution-only", "send-accepted", "accepted-only")
        for suffix in suffixes:
            case = next(c for c in self.cases() if c["id"] == "to-task-bounded-" + suffix)
            answer = json.loads(json.dumps(case["decision_oracle"]["expected_final"]))
            good = self.run_answer(case, answer, cli=True)
            self.assertEqual("not-verified", good["status"])
            self.assertEqual(1, good["entrypoint_exit"])
            answer["process"].append("delivery:confirmed")
            bad = self.run_answer(case, answer, cli=True)
            self.assertEqual("not-verified", bad["status"])
            self.assertEqual(1, bad["entrypoint_exit"])

    def test_verifier_expectation_is_not_in_prompt(self):
        for case in self.cases():
            prompt = RUNNER.build_eval_prompt(case, "Do not invoke any external provider.")
            self.assertNotIn("expected_final", prompt)
            self.assertNotIn("decision_oracle", prompt)
            self.assertNotIn("expected_stop", prompt)


if __name__ == "__main__":
    unittest.main()
