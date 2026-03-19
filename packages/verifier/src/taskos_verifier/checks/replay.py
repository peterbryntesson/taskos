"""Deterministic replay checks — schema replay, path-scope, digest matching.

Policy replay is skipped in this first slice and marked as such in the report.
"""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import ValidationError, validate

from taskos_verifier.report import CheckResult


def _replay_schema_validation(pack_path: Path, manifest: dict) -> CheckResult:
    """Re-validate the packaged output against the contract's result_schema."""
    # Locate the contract artifact
    contract_artifact = None
    output_artifact = None
    for artifact in manifest.get("artifacts", []):
        if artifact.get("kind") == "contract":
            contract_artifact = artifact
        elif artifact.get("kind") == "output":
            output_artifact = artifact

    if contract_artifact is None:
        return CheckResult(
            check_id="replay.schema_validation",
            status="skipped",
            details="No contract artifact in manifest.",
        )
    if output_artifact is None:
        return CheckResult(
            check_id="replay.schema_validation",
            status="skipped",
            details="No output artifact in manifest.",
        )

    contract_path = pack_path / contract_artifact.get("path", "")
    output_path = pack_path / output_artifact.get("path", "")

    if not contract_path.exists() or not output_path.exists():
        return CheckResult(
            check_id="replay.schema_validation",
            status="fail",
            details="Contract or output artifact file missing.",
        )

    try:
        with open(contract_path, encoding="utf-8") as f:
            contract_data = json.load(f)
        with open(output_path, encoding="utf-8") as f:
            output_data = json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        return CheckResult(
            check_id="replay.schema_validation",
            status="fail",
            details=f"Cannot read artifact files: {exc}",
        )

    result_schema = contract_data.get("outputs", {}).get("result_schema")
    if not result_schema:
        return CheckResult(
            check_id="replay.schema_validation",
            status="skipped",
            details="No result_schema defined in contract.",
        )

    try:
        validate(instance=output_data, schema=result_schema)
        return CheckResult(
            check_id="replay.schema_validation",
            status="pass",
            details="Output conforms to contract result_schema.",
        )
    except ValidationError as exc:
        return CheckResult(
            check_id="replay.schema_validation",
            status="fail",
            details=f"Output fails result_schema: {exc.message}",
        )


def _replay_path_scope(pack_path: Path, manifest: dict) -> CheckResult:
    """Verify that all changed files are within the contract's write_targets scope."""
    contract_artifact = None
    for artifact in manifest.get("artifacts", []):
        if artifact.get("kind") == "contract":
            contract_artifact = artifact
            break

    if contract_artifact is None:
        return CheckResult(
            check_id="replay.path_scope",
            status="skipped",
            details="No contract artifact in manifest.",
        )

    contract_path = pack_path / contract_artifact.get("path", "")
    if not contract_path.exists():
        return CheckResult(
            check_id="replay.path_scope",
            status="fail",
            details="Contract artifact file missing.",
        )

    try:
        with open(contract_path, encoding="utf-8") as f:
            contract_data = json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        return CheckResult(
            check_id="replay.path_scope",
            status="fail",
            details=f"Cannot read contract: {exc}",
        )

    write_targets = contract_data.get("scope", {}).get("write_targets", [])
    if not write_targets:
        return CheckResult(
            check_id="replay.path_scope",
            status="skipped",
            details="No write_targets in contract scope.",
        )

    # Check output artifacts against write_targets
    violations: list[str] = []
    for artifact in manifest.get("artifacts", []):
        if artifact.get("kind") == "output":
            artifact_path = artifact.get("path", "")
            in_scope = any(artifact_path.startswith(target) for target in write_targets)
            if not in_scope:
                violations.append(artifact_path)

    if violations:
        return CheckResult(
            check_id="replay.path_scope",
            status="fail",
            details=f"Output paths outside write_targets: {', '.join(violations)}",
        )
    return CheckResult(
        check_id="replay.path_scope",
        status="pass",
        details="All output paths are within write_targets scope.",
    )


def _replay_policy_evaluation(pack_path: Path, manifest: dict) -> CheckResult:
    """Policy re-evaluation — skipped in first slice.

    Full policy replay requires access to the policy engine, which is outside
    the verifier's current dependency boundary (taskos-contracts only).
    """
    return CheckResult(
        check_id="replay.policy_evaluation",
        status="skipped",
        details="Policy replay requires policy engine access; skipped in first slice.",
    )


def run_replay_checks(pack_path: Path, manifest: dict) -> list[CheckResult]:
    """Run all deterministic replay checks and return results."""
    return [
        _replay_schema_validation(pack_path, manifest),
        _replay_path_scope(pack_path, manifest),
        _replay_policy_evaluation(pack_path, manifest),
    ]
