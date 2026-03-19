"""Evidence assembly utilities — builds the evidence pack with digest-indexed manifest."""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import UTC, datetime
from pathlib import Path

from taskos_contracts.models import EvidenceArtifact, EvidenceManifest
from taskos_contracts.models.evidence import ManifestContractRef, ManifestRequestRef

from taskos_runtime.state import RuntimeState


def sha256_digest(data: bytes) -> str:
    """Compute sha256:hex digest of raw bytes."""
    return f"sha256:{hashlib.sha256(data).hexdigest()}"


def _write_json_artifact(target: Path, data: dict | list) -> str:
    """Write a JSON artifact and return its sha256 digest."""
    content = json.dumps(data, indent=2, sort_keys=True, default=str).encode("utf-8")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    return sha256_digest(content)


def assemble_evidence_pack(state: RuntimeState) -> Path:
    """Assemble the full evidence-pack directory with manifest.json.

    Directory structure:
        evidence-pack/
            manifest.json
            contract.json
            side_effect_manifest.json
            outputs/
            approvals/
            validations/
            recourse/
            trace/
    """
    base_dir = state.checkpoint_dir / "evidence-pack"
    base_dir.mkdir(parents=True, exist_ok=True)

    artifacts: list[EvidenceArtifact] = []

    # 1. Contract snapshot
    contract_data = state.contract.model_dump(mode="json", exclude_none=True)
    _fix_contract_field_names(contract_data)
    contract_digest = _write_json_artifact(base_dir / "contract.json", contract_data)
    artifacts.append(
        EvidenceArtifact(
            id="contract_snapshot",
            kind="contract",
            path="contract.json",
            digest=contract_digest,
        )
    )

    # 2. Side-effect manifest
    se_manifest = {
        "contract_id": state.contract.contract_id,
        "write_targets": state.contract.scope.write_targets,
        "permitted_edits": [pe.model_dump(mode="json") for pe in (state.contract.permissions.permitted_edits or [])],
        "side_effects": state.contract.permissions.side_effects,
    }
    se_digest = _write_json_artifact(base_dir / "side_effect_manifest.json", se_manifest)
    artifacts.append(
        EvidenceArtifact(
            id="side_effect_manifest",
            kind="side_effect_manifest",
            path="side_effect_manifest.json",
            digest=se_digest,
        )
    )

    # 3. Candidate outputs
    outputs_dir = base_dir / "outputs"
    outputs_dir.mkdir(exist_ok=True)
    if state.candidate_output:
        out_digest = _write_json_artifact(outputs_dir / "candidate_output.json", state.candidate_output)
        artifacts.append(
            EvidenceArtifact(
                id="candidate_output",
                kind="candidate_output",
                path="outputs/candidate_output.json",
                digest=out_digest,
            )
        )

    # 4. Approval records
    approvals_dir = base_dir / "approvals"
    approvals_dir.mkdir(exist_ok=True)
    for i, record in enumerate(state.approval_records):
        record_data = record.model_dump(mode="json")
        digest = _write_json_artifact(approvals_dir / f"approval_{i:03d}.json", record_data)
        artifacts.append(
            EvidenceArtifact(
                id=f"approval_{i:03d}",
                kind="approval_record",
                path=f"approvals/approval_{i:03d}.json",
                digest=digest,
            )
        )

    # 5. Validation results
    validations_dir = base_dir / "validations"
    validations_dir.mkdir(exist_ok=True)
    for i, result in enumerate(state.validator_results):
        result_data = result.model_dump(mode="json")
        digest = _write_json_artifact(validations_dir / f"validation_{i:03d}.json", result_data)
        artifacts.append(
            EvidenceArtifact(
                id=f"validation_{i:03d}",
                kind="validator_report",
                path=f"validations/validation_{i:03d}.json",
                digest=digest,
            )
        )

    # 6. Recourse events
    recourse_dir = base_dir / "recourse"
    recourse_dir.mkdir(exist_ok=True)
    for i, event in enumerate(state.recourse_events):
        event_data = event.model_dump(mode="json")
        digest = _write_json_artifact(recourse_dir / f"recourse_{i:03d}.json", event_data)
        artifacts.append(
            EvidenceArtifact(
                id=f"recourse_{i:03d}",
                kind="recourse_event",
                path=f"recourse/recourse_{i:03d}.json",
                digest=digest,
            )
        )

    # 7. Policy results
    for i, pr in enumerate(state.policy_results):
        pr_data = pr.model_dump(mode="json")
        digest = _write_json_artifact(base_dir / f"policy_result_{i:03d}.json", pr_data)
        artifacts.append(
            EvidenceArtifact(
                id=f"policy_result_{i:03d}",
                kind="policy_decision",
                path=f"policy_result_{i:03d}.json",
                digest=digest,
            )
        )

    # 8. Trace placeholder
    trace_dir = base_dir / "trace"
    trace_dir.mkdir(exist_ok=True)
    trace_data = {"spans": [], "note": "Trace collection placeholder for slice 1"}
    trace_digest = _write_json_artifact(trace_dir / "trace_bundle.json", trace_data)
    artifacts.append(
        EvidenceArtifact(
            id="trace_bundle",
            kind="trace",
            path="trace/trace_bundle.json",
            digest=trace_digest,
        )
    )

    # Build validator versions map
    validator_versions: dict[str, str] = {}
    for vr in state.validator_results:
        validator_versions[vr.validator_id] = "0.1.0"

    # Generate manifest
    manifest = EvidenceManifest(
        manifest_id=str(uuid.uuid4()),
        manifest_version="0.1.0",
        contract_version=state.contract.contract_version,
        renderer_version="0.1.0",
        runtime_version="0.1.0",
        validator_versions=validator_versions,
        policy_bundle_version="0.1.0",
        contract_ref=ManifestContractRef(
            contract_id=state.contract.contract_id,
            contract_version=state.contract.contract_version,
        ),
        request_ref=ManifestRequestRef(request_id=state.run_id),
        artifacts=artifacts,
        outcome="success" if state.current_phase == "evidence_pack" else "failure",
        created_at=datetime.now(UTC),
    )

    manifest_data = manifest.model_dump(mode="json")
    _write_json_artifact(base_dir / "manifest.json", manifest_data)

    # Store artifact list in state for reference
    state.evidence_artifacts = artifacts

    return base_dir


def _fix_contract_field_names(data: dict) -> None:
    """Fix Pydantic field names to match JSON Schema property names.

    Pydantic dumps 'input_schema' but the JSON Schema expects 'inputSchema'.
    Removes the field entirely when the value is None.
    """
    permissions = data.get("permissions", {})
    tools = permissions.get("tools", [])
    for tool in tools:
        if isinstance(tool, dict) and "input_schema" in tool:
            value = tool.pop("input_schema")
            if value is not None:
                tool["inputSchema"] = value
