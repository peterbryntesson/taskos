"""Tests for deterministic replay checks."""

from __future__ import annotations

import json
from pathlib import Path

from taskos_verifier.checks.replay import run_replay_checks


class TestReplayChecks:
    def test_good_pack_schema_replay_passes(self, good_pack: Path) -> None:
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_replay_checks(good_pack, manifest)
        schema_check = next(r for r in results if r.check_id == "replay.schema_validation")
        assert schema_check.status == "pass"

    def test_invalid_output_fails_schema_replay(self, good_pack: Path) -> None:
        # Write output that violates result_schema (missing required "status")
        (good_pack / "output" / "result.json").write_text('{"wrong_field": 123}', encoding="utf-8")
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_replay_checks(good_pack, manifest)
        schema_check = next(r for r in results if r.check_id == "replay.schema_validation")
        assert schema_check.status == "fail"

    def test_path_scope_passes_for_good_pack(self, good_pack: Path) -> None:
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_replay_checks(good_pack, manifest)
        scope_check = next(r for r in results if r.check_id == "replay.path_scope")
        assert scope_check.status == "pass"

    def test_path_scope_fails_for_out_of_bounds(self, good_pack: Path) -> None:
        # Change the output artifact path to be outside write_targets
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        for artifact in manifest["artifacts"]:
            if artifact["kind"] == "output":
                artifact["path"] = "secrets/stolen.json"
        (good_pack / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        results = run_replay_checks(good_pack, manifest)
        scope_check = next(r for r in results if r.check_id == "replay.path_scope")
        assert scope_check.status == "fail"
        assert "outside" in scope_check.details.lower()

    def test_policy_replay_is_skipped(self, good_pack: Path) -> None:
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_replay_checks(good_pack, manifest)
        policy_check = next(r for r in results if r.check_id == "replay.policy_evaluation")
        assert policy_check.status == "skipped"
