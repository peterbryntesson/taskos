"""Tests for referential integrity checks."""

from __future__ import annotations

import json
from pathlib import Path

from taskos_verifier.checks.referential import run_referential_checks


class TestReferentialChecks:
    def test_good_pack_passes(self, good_pack: Path) -> None:
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_referential_checks(good_pack, manifest)
        assert all(r.status == "pass" for r in results)

    def test_missing_artifact_path_detected(self, good_pack: Path) -> None:
        (good_pack / "contract.json").unlink()
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_referential_checks(good_pack, manifest)
        path_checks = [r for r in results if r.check_id.startswith("referential.path.")]
        failed = [r for r in path_checks if r.status == "fail"]
        assert len(failed) >= 1

    def test_contract_id_mismatch_detected(self, good_pack: Path) -> None:
        # Modify the contract file to have a different contract_id
        contract_path = good_pack / "contract.json"
        contract = json.loads(contract_path.read_text(encoding="utf-8"))
        contract["contract_id"] = "wrong-id"
        contract_path.write_text(json.dumps(contract, indent=2), encoding="utf-8")

        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_referential_checks(good_pack, manifest)
        id_check = next(r for r in results if r.check_id == "referential.contract_id")
        assert id_check.status == "fail"
        assert "mismatch" in id_check.details.lower()

    def test_missing_version_fields_detected(self, good_pack: Path) -> None:
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        del manifest["renderer_version"]
        results = run_referential_checks(good_pack, manifest)
        version_check = next(r for r in results if r.check_id == "referential.version_fields")
        assert version_check.status == "fail"
        assert "renderer_version" in version_check.details
