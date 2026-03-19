"""YAML parse validator — ensures output YAML is syntactically valid."""

from __future__ import annotations

from datetime import UTC, datetime

import yaml
from taskos_contracts.models import Finding, ValidatorResult


def validate_yaml_parse(candidate_output: dict, contract_context: dict) -> ValidatorResult:
    """Validate that the candidate output contains parseable YAML."""
    workflow_content = candidate_output.get("workflow_content", "")

    findings: list[Finding] = []
    status = "pass"

    if not workflow_content:
        findings.append(
            Finding(
                severity="error",
                message="No workflow_content in candidate output",
                rule_id="yaml.parse.missing_content",
            )
        )
        status = "fail"
    else:
        try:
            doc = yaml.safe_load(workflow_content)
            if not isinstance(doc, dict):
                findings.append(
                    Finding(
                        severity="error",
                        message="YAML parsed but result is not a mapping",
                        rule_id="yaml.parse.not_mapping",
                    )
                )
                status = "fail"
        except yaml.YAMLError as exc:
            findings.append(
                Finding(
                    severity="error",
                    message=f"YAML parse error: {exc}",
                    rule_id="yaml.parse.syntax_error",
                )
            )
            status = "fail"

    return ValidatorResult(
        validator_id="yaml.parse",
        validator_type="syntax",
        status=status,
        findings=findings,
        target=contract_context.get("target_file"),
        executed_at=datetime.now(UTC),
    )
