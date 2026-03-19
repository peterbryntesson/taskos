"""Allowed-paths-only validator — ensures only write_targets were modified."""

from __future__ import annotations

from datetime import UTC, datetime

from taskos_contracts.models import Finding, ValidatorResult


def validate_allowed_paths(candidate_output: dict, contract_context: dict) -> ValidatorResult:
    """Validate that the candidate only modified files in scope.write_targets."""
    write_targets = set(contract_context.get("write_targets", []))
    modified_files = set(candidate_output.get("modified_files", []))

    findings: list[Finding] = []
    status = "pass"

    out_of_bounds = modified_files - write_targets
    if out_of_bounds:
        for path in sorted(out_of_bounds):
            findings.append(
                Finding(
                    severity="error",
                    message=f"File '{path}' is not in write_targets",
                    path=path,
                    rule_id="policy.allowed_paths_only.out_of_bounds",
                )
            )
        status = "fail"

    return ValidatorResult(
        validator_id="policy.allowed_paths_only",
        validator_type="policy",
        status=status,
        findings=findings,
        target=", ".join(sorted(write_targets)) if write_targets else None,
        executed_at=datetime.now(UTC),
    )
