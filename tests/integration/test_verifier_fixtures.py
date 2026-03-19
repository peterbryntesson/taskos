"""Verifier fixture tests — parametrized tests with known-good and known-bad evidence packs."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from taskos_runtime.pipeline import run_pipeline
from taskos_testkit.fixtures import DEMO_CONTRACT_PATH, RECOURSE_RESPONSES
from taskos_verifier.cli import verify_pack


@pytest.fixture
async def good_evidence_pack(tmp_path: Path) -> Path:
    """Generate a known-good evidence pack by running the full pipeline."""
    result = await run_pipeline(
        contract_path=DEMO_CONTRACT_PATH,
        responses=RECOURSE_RESPONSES,
        run_id="fixture-good",
        auto_approve=True,
        checkpoint_dir=tmp_path / "run",
    )
    assert result.outcome.status == "success"
    return Path(result.outcome.evidence_dir)


def _copy_pack(source: Path, dest: Path) -> Path:
    """Copy an evidence pack directory to a new location."""
    shutil.copytree(source, dest)
    return dest


class TestVerifierWithGoodPack:
    """Verify that a pipeline-produced evidence pack passes all checks."""

    @pytest.mark.anyio
    async def test_good_pack_passes_all_checks(self, good_evidence_pack: Path) -> None:
        report = verify_pack(good_evidence_pack)
        failed = [c for c in report.checks if c.status == "fail"]
        assert report.overall_status == "pass", f"Good pack failed: {failed}"

    @pytest.mark.anyio
    async def test_good_pack_has_passing_digest_checks(self, good_evidence_pack: Path) -> None:
        report = verify_pack(good_evidence_pack)
        digest_checks = [c for c in report.checks if c.check_id.startswith("digest.")]
        assert len(digest_checks) > 0
        assert all(c.status == "pass" for c in digest_checks)

    @pytest.mark.anyio
    async def test_good_pack_has_passing_referential_checks(self, good_evidence_pack: Path) -> None:
        report = verify_pack(good_evidence_pack)
        ref_checks = [c for c in report.checks if c.check_id.startswith("referential.")]
        assert len(ref_checks) > 0
        assert all(c.status == "pass" for c in ref_checks)


class TestVerifierWithBadDigestPack:
    """Verify that tampered digests are detected."""

    @pytest.mark.anyio
    async def test_tampered_digest_detected(self, good_evidence_pack: Path, tmp_path: Path) -> None:
        bad_pack = _copy_pack(good_evidence_pack, tmp_path / "bad-digest-pack")

        # Tamper with the contract.json content (changes its digest)
        contract_path = bad_pack / "contract.json"
        data = json.loads(contract_path.read_text(encoding="utf-8"))
        data["TAMPERED"] = True
        contract_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

        report = verify_pack(bad_pack)
        digest_checks = [c for c in report.checks if c.check_id.startswith("digest.")]
        failed_digests = [c for c in digest_checks if c.status == "fail"]
        assert len(failed_digests) >= 1
        assert any("mismatch" in c.details.lower() or "Digest mismatch" in c.details for c in failed_digests)


class TestVerifierWithBadSchemaPack:
    """Verify that schema violations are detected."""

    @pytest.mark.anyio
    async def test_invalid_manifest_schema_detected(self, good_evidence_pack: Path, tmp_path: Path) -> None:
        bad_pack = _copy_pack(good_evidence_pack, tmp_path / "bad-schema-pack")

        # Corrupt the manifest to violate the schema
        manifest_path = bad_pack / "manifest.json"
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        del data["manifest_version"]  # Remove required field
        manifest_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

        report = verify_pack(bad_pack)
        schema_checks = [c for c in report.checks if c.check_id.startswith("schema.")]
        failed_schemas = [c for c in schema_checks if c.status == "fail"]
        assert len(failed_schemas) >= 1


class TestVerifierWithBadReferentialPack:
    """Verify that missing artifact files are detected."""

    @pytest.mark.anyio
    async def test_missing_artifact_detected(self, good_evidence_pack: Path, tmp_path: Path) -> None:
        bad_pack = _copy_pack(good_evidence_pack, tmp_path / "bad-referential-pack")

        # Delete an artifact that the manifest references
        contract_path = bad_pack / "contract.json"
        if contract_path.exists():
            contract_path.unlink()

        report = verify_pack(bad_pack)
        ref_checks = [
            c for c in report.checks if c.check_id.startswith("referential.") or c.check_id.startswith("digest.")
        ]
        failed = [c for c in ref_checks if c.status == "fail"]
        assert len(failed) >= 1
        assert any("not found" in c.details.lower() or "missing" in c.details.lower() for c in failed)


class TestVerifierIndependence:
    """Verify the verifier only imports from taskos_contracts and taskos_verifier."""

    def test_verifier_does_not_import_runtime(self) -> None:
        """Ensure taskos_verifier module tree has no imports from taskos_runtime."""
        import importlib
        import pkgutil

        import taskos_verifier

        runtime_imports = []
        for _importer, modname, _ispkg in pkgutil.walk_packages(taskos_verifier.__path__, prefix="taskos_verifier."):
            # Skip __main__ — it executes click CLI on import
            if modname.endswith(".__main__"):
                continue
            mod = importlib.import_module(modname)
            source_file = getattr(mod, "__file__", None)
            if source_file:
                content = Path(source_file).read_text(encoding="utf-8")
                if "taskos_runtime" in content:
                    runtime_imports.append(modname)

        assert runtime_imports == [], f"Verifier modules import from taskos_runtime: {runtime_imports}"
