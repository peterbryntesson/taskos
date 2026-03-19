"""Tests for digest recomputation checks."""

from __future__ import annotations

import json
from pathlib import Path

from taskos_verifier.checks.digest import run_digest_checks


class TestDigestChecks:
    def test_good_pack_digests_match(self, good_pack: Path) -> None:
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_digest_checks(good_pack, manifest)
        assert all(r.status == "pass" for r in results)

    def test_tampered_artifact_detected(self, good_pack: Path) -> None:
        # Tamper with one byte of the output file
        output_path = good_pack / "output" / "result.json"
        output_path.write_text('{"status": "TAMPERED"}', encoding="utf-8")
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_digest_checks(good_pack, manifest)
        output_check = next(r for r in results if r.check_id == "digest.output")
        assert output_check.status == "fail"
        assert "mismatch" in output_check.details.lower()

    def test_missing_artifact_file(self, good_pack: Path) -> None:
        (good_pack / "contract.json").unlink()
        manifest = json.loads((good_pack / "manifest.json").read_text(encoding="utf-8"))
        results = run_digest_checks(good_pack, manifest)
        contract_check = next(r for r in results if r.check_id == "digest.contract")
        assert contract_check.status == "fail"
        assert "not found" in contract_check.details.lower()
