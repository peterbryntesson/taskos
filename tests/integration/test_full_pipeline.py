"""Full pipeline integration tests — Studio → Runtime → Verifier with seeded mock executor."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from taskos_runtime.pipeline import run_pipeline
from taskos_testkit.fixtures import (
    DEMO_CONTRACT_PATH,
    RECOURSE_RESPONSES,
    SUCCESS_RESPONSES,
)


class TestFullPipelineIntegration:
    """End-to-end integration tests exercising the full governed delegation flow."""

    @pytest.mark.anyio
    async def test_recourse_pipeline_produces_valid_evidence(self, tmp_path: Path) -> None:
        """Bad output → recourse → good output → success with valid evidence pack."""
        result = await run_pipeline(
            contract_path=DEMO_CONTRACT_PATH,
            responses=RECOURSE_RESPONSES,
            run_id="integration-recourse",
            auto_approve=True,
            checkpoint_dir=tmp_path,
        )

        assert result.outcome.status == "success"
        assert result.outcome.evidence_dir is not None

        evidence_dir = Path(result.outcome.evidence_dir)
        assert evidence_dir.exists()
        assert (evidence_dir / "manifest.json").exists()

        # Load manifest and check structure
        manifest = json.loads((evidence_dir / "manifest.json").read_text(encoding="utf-8"))
        assert manifest["outcome"] == "success"

        # Verify artifact count — contract, side_effect_manifest, candidate_output,
        # approvals, validations (2 rounds), recourse events, policy results, trace
        artifact_ids = [a["id"] for a in manifest["artifacts"]]
        assert "contract_snapshot" in artifact_ids
        assert "side_effect_manifest" in artifact_ids
        assert "candidate_output" in artifact_ids
        assert "trace_bundle" in artifact_ids

        # Should have recourse events (1 retry after first failure)
        recourse_artifacts = [a for a in manifest["artifacts"] if a["kind"] == "recourse_event"]
        assert len(recourse_artifacts) >= 1

        # Should have approval records
        approval_artifacts = [a for a in manifest["artifacts"] if a["kind"] == "approval_record"]
        assert len(approval_artifacts) >= 1

        # Should have validator reports (at least 2 rounds of validation)
        validator_artifacts = [a for a in manifest["artifacts"] if a["kind"] == "validator_report"]
        assert len(validator_artifacts) >= 2

    @pytest.mark.anyio
    async def test_recourse_pipeline_passes_verification(self, tmp_path: Path) -> None:
        """Evidence pack from the recourse pipeline passes independent verification."""
        result = await run_pipeline(
            contract_path=DEMO_CONTRACT_PATH,
            responses=RECOURSE_RESPONSES,
            run_id="integration-verify",
            auto_approve=True,
            checkpoint_dir=tmp_path,
        )

        assert result.outcome.status == "success"
        assert result.verification is not None
        assert result.verification.overall_status == "pass", (
            f"Verification failed: {[c for c in result.verification.checks if c.status == 'fail']}"
        )

    @pytest.mark.anyio
    async def test_success_pipeline_single_attempt(self, tmp_path: Path) -> None:
        """Good output on first attempt → success with no recourse."""
        result = await run_pipeline(
            contract_path=DEMO_CONTRACT_PATH,
            responses=SUCCESS_RESPONSES,
            run_id="integration-success",
            auto_approve=True,
            checkpoint_dir=tmp_path,
        )

        assert result.outcome.status == "success"
        assert result.outcome.evidence_dir is not None

        evidence_dir = Path(result.outcome.evidence_dir)
        manifest = json.loads((evidence_dir / "manifest.json").read_text(encoding="utf-8"))

        # No recourse events for single-attempt success
        recourse_artifacts = [a for a in manifest["artifacts"] if a["kind"] == "recourse_event"]
        assert len(recourse_artifacts) == 0

    @pytest.mark.anyio
    async def test_pipeline_produces_instruction_pack(self, tmp_path: Path) -> None:
        """Pipeline returns the Studio-rendered instruction pack."""
        result = await run_pipeline(
            contract_path=DEMO_CONTRACT_PATH,
            responses=SUCCESS_RESPONSES,
            run_id="integration-pack",
            auto_approve=True,
            checkpoint_dir=tmp_path,
        )

        assert result.instruction_pack is not None
        assert "system_prompt" in result.instruction_pack
        assert "response_format" in result.instruction_pack

    @pytest.mark.anyio
    async def test_two_attempts_recorded_in_recourse_flow(self, tmp_path: Path) -> None:
        """Exactly 2 execution attempts and 1 recourse event in the recourse flow."""
        result = await run_pipeline(
            contract_path=DEMO_CONTRACT_PATH,
            responses=RECOURSE_RESPONSES,
            run_id="integration-attempts",
            auto_approve=True,
            checkpoint_dir=tmp_path,
        )

        assert result.outcome.status == "success"
        evidence_dir = Path(result.outcome.evidence_dir)
        manifest = json.loads((evidence_dir / "manifest.json").read_text(encoding="utf-8"))

        recourse_artifacts = [a for a in manifest["artifacts"] if a["kind"] == "recourse_event"]
        assert len(recourse_artifacts) == 1

        # Should have validator reports from both attempts
        validator_artifacts = [a for a in manifest["artifacts"] if a["kind"] == "validator_report"]
        assert len(validator_artifacts) >= 2
