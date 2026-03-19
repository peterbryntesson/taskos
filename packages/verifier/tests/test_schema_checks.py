"""Tests for schema validation checks."""

from __future__ import annotations

import json
from pathlib import Path

from taskos_verifier.checks.schema import run_schema_checks


class TestSchemaChecks:
    def test_valid_manifest_passes(self, good_pack: Path) -> None:
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_schema_checks(good_pack, manifest)
        manifest_check = next(r for r in results if r.check_id == "schema.manifest")
        assert manifest_check.status == "pass"

    def test_invalid_manifest_fails(self, bad_manifest_pack: Path) -> None:
        manifest = json.loads((bad_manifest_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_schema_checks(bad_manifest_pack, manifest)
        manifest_check = next(r for r in results if r.check_id == "schema.manifest")
        assert manifest_check.status == "fail"

    def test_artifact_schema_validation(self, good_pack: Path) -> None:
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_schema_checks(good_pack, manifest)
        artifact_checks = [r for r in results if r.check_id.startswith("schema.artifact.")]
        assert len(artifact_checks) > 0
        for check in artifact_checks:
            assert check.status == "pass"

    def test_invalid_artifact_fails(self, good_pack: Path) -> None:
        # Corrupt the policy-decision file to be invalid
        (good_pack / "policy-decision.json").write_text('{"bad": "data"}', encoding="utf-8")
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_schema_checks(good_pack, manifest)
        policy_check = next(r for r in results if r.check_id == "schema.artifact.policy")
        assert policy_check.status == "fail"

    def test_missing_artifact_file_fails(self, good_pack: Path) -> None:
        (good_pack / "contract.json").unlink()
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_schema_checks(good_pack, manifest)
        contract_check = next(r for r in results if r.check_id == "schema.artifact.contract")
        assert contract_check.status == "fail"
