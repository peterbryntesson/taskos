"""Referential integrity checks for evidence packs."""

from __future__ import annotations

import json
from pathlib import Path

from taskos_verifier.report import CheckResult


def _check_artifact_paths_exist(pack_path: Path, manifest: dict) -> list[CheckResult]:
    """Verify all artifact paths in the manifest point to existing files."""
    results: list[CheckResult] = []
    for artifact in manifest.get("artifacts", []):
        artifact_id = artifact.get("id", "unknown")
        relative_path = artifact.get("path")
        check_id = f"referential.path.{artifact_id}"

        if not relative_path:
            results.append(CheckResult(check_id=check_id, status="fail", details="Artifact has no path field."))
            continue

        artifact_path = pack_path / relative_path
        if artifact_path.exists():
            results.append(CheckResult(check_id=check_id, status="pass", details=f"File exists: {relative_path}"))
        else:
            results.append(CheckResult(check_id=check_id, status="fail", details=f"File missing: {relative_path}"))
    return results


def _check_contract_id_match(pack_path: Path, manifest: dict) -> CheckResult:
    """Verify contract_id in manifest matches the referenced contract file."""
    contract_ref = manifest.get("contract_ref", {})
    expected_contract_id = contract_ref.get("contract_id")

    if not expected_contract_id:
        return CheckResult(
            check_id="referential.contract_id",
            status="skipped",
            details="No contract_ref.contract_id in manifest.",
        )

    # Find the contract artifact
    contract_artifact = None
    for artifact in manifest.get("artifacts", []):
        if artifact.get("kind") == "contract":
            contract_artifact = artifact
            break

    if contract_artifact is None:
        return CheckResult(
            check_id="referential.contract_id",
            status="skipped",
            details="No contract artifact found in manifest.",
        )

    contract_path = pack_path / contract_artifact.get("path", "")
    if not contract_path.exists():
        return CheckResult(
            check_id="referential.contract_id",
            status="fail",
            details="Contract artifact file not found.",
        )

    try:
        with open(contract_path, encoding="utf-8") as f:
            contract_data = json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        return CheckResult(
            check_id="referential.contract_id",
            status="fail",
            details=f"Cannot read contract file: {exc}",
        )

    actual_contract_id = contract_data.get("contract_id")
    if actual_contract_id == expected_contract_id:
        return CheckResult(
            check_id="referential.contract_id",
            status="pass",
            details=f"Contract ID matches: {expected_contract_id}",
        )
    return CheckResult(
        check_id="referential.contract_id",
        status="fail",
        details=f"Contract ID mismatch: manifest says '{expected_contract_id}', file says '{actual_contract_id}'",
    )


def _check_version_fields_present(manifest: dict) -> CheckResult:
    """Verify required version fields are present in the manifest."""
    required_fields = [
        "contract_version",
        "renderer_version",
        "runtime_version",
        "validator_versions",
        "policy_bundle_version",
    ]
    missing = [f for f in required_fields if not manifest.get(f)]
    if missing:
        return CheckResult(
            check_id="referential.version_fields",
            status="fail",
            details=f"Missing version fields: {', '.join(missing)}",
        )
    return CheckResult(
        check_id="referential.version_fields",
        status="pass",
        details="All required version fields present.",
    )


def run_referential_checks(pack_path: Path, manifest: dict) -> list[CheckResult]:
    """Run all referential integrity checks and return results."""
    results: list[CheckResult] = []
    results.extend(_check_artifact_paths_exist(pack_path, manifest))
    results.append(_check_contract_id_match(pack_path, manifest))
    results.append(_check_version_fields_present(manifest))
    return results
