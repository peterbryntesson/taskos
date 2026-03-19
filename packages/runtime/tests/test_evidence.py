"""Tests for evidence assembly and manifest generation."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from conftest import DEMO_CONTRACT_PATH
from taskos_contracts.models import TaskContract
from taskos_runtime.evidence import assemble_evidence_pack, sha256_digest
from taskos_runtime.state import RuntimeState


@pytest.fixture
def state_with_output(tmp_path: Path) -> RuntimeState:
    """Create a RuntimeState with a candidate output for evidence assembly."""
    raw_json = DEMO_CONTRACT_PATH.read_bytes()
    contract = TaskContract.model_validate_json(raw_json)
    state = RuntimeState(
        contract=contract,
        run_id="test-run-evidence",
        checkpoint_dir=tmp_path,
        current_phase="evidence_pack",
    )
    state.candidate_output = {
        "workflow_content": "name: CI\npermissions:\n  contents: read\n",
        "repaired_file_path": ".github/workflows/demo-ci.yml",
    }
    return state


class TestEvidenceAssembly:
    def test_assemble_creates_directory_structure(self, state_with_output: RuntimeState) -> None:
        evidence_dir = assemble_evidence_pack(state_with_output)
        assert evidence_dir.is_dir()
        assert (evidence_dir / "manifest.json").exists()
        assert (evidence_dir / "contract.json").exists()
        assert (evidence_dir / "outputs").is_dir()
        assert (evidence_dir / "approvals").is_dir()
        assert (evidence_dir / "validations").is_dir()
        assert (evidence_dir / "recourse").is_dir()
        assert (evidence_dir / "trace").is_dir()

    def test_manifest_is_valid_json(self, state_with_output: RuntimeState) -> None:
        evidence_dir = assemble_evidence_pack(state_with_output)
        manifest = json.loads((evidence_dir / "manifest.json").read_text(encoding="utf-8"))
        assert "manifest_id" in manifest
        assert "artifacts" in manifest
        assert manifest["outcome"] == "success"
        assert manifest["contract_ref"]["contract_id"] == state_with_output.contract.contract_id

    def test_artifacts_have_digests(self, state_with_output: RuntimeState) -> None:
        evidence_dir = assemble_evidence_pack(state_with_output)
        manifest = json.loads((evidence_dir / "manifest.json").read_text(encoding="utf-8"))
        for artifact in manifest["artifacts"]:
            assert artifact["digest"].startswith("sha256:")
            # Verify digest matches actual file content
            artifact_path = evidence_dir / artifact["path"]
            if artifact_path.exists():
                actual_digest = sha256_digest(artifact_path.read_bytes())
                assert artifact["digest"] == actual_digest

    def test_contract_snapshot_matches(self, state_with_output: RuntimeState) -> None:
        evidence_dir = assemble_evidence_pack(state_with_output)
        contract_in_pack = json.loads((evidence_dir / "contract.json").read_text(encoding="utf-8"))
        assert contract_in_pack["contract_id"] == state_with_output.contract.contract_id

    def test_candidate_output_written(self, state_with_output: RuntimeState) -> None:
        evidence_dir = assemble_evidence_pack(state_with_output)
        output_path = evidence_dir / "outputs" / "candidate_output.json"
        assert output_path.exists()
        data = json.loads(output_path.read_text(encoding="utf-8"))
        assert "workflow_content" in data


class TestSha256Digest:
    def test_known_digest(self) -> None:
        digest = sha256_digest(b"hello")
        assert digest.startswith("sha256:")
        assert len(digest) == 71  # "sha256:" (7) + 64 hex chars
