"""Schema validation checks for evidence pack artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import ValidationError
from taskos_contracts.schema_loader import validate_instance

from taskos_verifier.report import CheckResult

# Maps artifact kinds to their expected schema names.
_KIND_SCHEMA_MAP: dict[str, str] = {
    "contract": "task-contract.schema.json",
    "policy-decision": "policy-decision.schema.json",
    "validator-result": "validator-result.schema.json",
}


def _validate_manifest_schema(manifest: dict) -> CheckResult:
    """Validate the manifest itself against the evidence-manifest schema."""
    try:
        validate_instance(manifest, "evidence-manifest.schema.json")
        return CheckResult(check_id="schema.manifest", status="pass", details="Manifest conforms to schema.")
    except ValidationError as exc:
        return CheckResult(check_id="schema.manifest", status="fail", details=f"Manifest schema error: {exc.message}")


def _validate_artifact_schema(pack_path: Path, artifact: dict) -> CheckResult | None:
    """Validate an artifact file against the schema for its kind, if applicable."""
    kind = artifact.get("kind", "")
    schema_name = _KIND_SCHEMA_MAP.get(kind)
    if schema_name is None:
        return None  # No schema validation for this artifact kind.

    artifact_id = artifact.get("id", "unknown")
    artifact_path = pack_path / artifact.get("path", "")
    check_id = f"schema.artifact.{artifact_id}"

    if not artifact_path.exists():
        return CheckResult(check_id=check_id, status="fail", details=f"Artifact file not found: {artifact_path.name}")

    try:
        with open(artifact_path, encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        return CheckResult(check_id=check_id, status="fail", details=f"Cannot read artifact: {exc}")

    try:
        validate_instance(data, schema_name)
        return CheckResult(
            check_id=check_id,
            status="pass",
            details=f"Artifact '{artifact_id}' conforms to {schema_name}.",
        )
    except ValidationError as exc:
        return CheckResult(
            check_id=check_id,
            status="fail",
            details=f"Artifact '{artifact_id}' schema error: {exc.message}",
        )


def run_schema_checks(pack_path: Path, manifest: dict) -> list[CheckResult]:
    """Run all schema validation checks and return results."""
    results: list[CheckResult] = []

    results.append(_validate_manifest_schema(manifest))

    for artifact in manifest.get("artifacts", []):
        result = _validate_artifact_schema(pack_path, artifact)
        if result is not None:
            results.append(result)

    return results
