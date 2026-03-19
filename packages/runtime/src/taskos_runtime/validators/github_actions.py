"""GitHub Actions explicit-permissions validator — ensures write-all/read-all absent."""

from __future__ import annotations

from datetime import UTC, datetime

import yaml
from taskos_contracts.models import Finding, ValidatorResult

_OVERLY_PERMISSIVE = {"write-all", "read-all"}


def validate_explicit_permissions(candidate_output: dict, contract_context: dict) -> ValidatorResult:
    """Validate that the workflow uses explicit per-scope permissions, not write-all/read-all."""
    workflow_content = candidate_output.get("workflow_content", "")

    findings: list[Finding] = []
    status = "pass"

    if not workflow_content:
        findings.append(
            Finding(
                severity="error",
                message="No workflow_content in candidate output",
                rule_id="policy.github_actions.explicit_permissions.missing_content",
            )
        )
        return ValidatorResult(
            validator_id="policy.github_actions.explicit_permissions",
            validator_type="policy",
            status="fail",
            findings=findings,
            target=contract_context.get("target_file"),
            executed_at=datetime.now(UTC),
        )

    try:
        doc = yaml.safe_load(workflow_content)
    except yaml.YAMLError:
        findings.append(
            Finding(
                severity="error",
                message="Cannot validate permissions — YAML is invalid",
                rule_id="policy.github_actions.explicit_permissions.yaml_error",
            )
        )
        return ValidatorResult(
            validator_id="policy.github_actions.explicit_permissions",
            validator_type="policy",
            status="fail",
            findings=findings,
            target=contract_context.get("target_file"),
            executed_at=datetime.now(UTC),
        )

    if not isinstance(doc, dict):
        findings.append(
            Finding(
                severity="error",
                message="Workflow is not a YAML mapping",
                rule_id="policy.github_actions.explicit_permissions.not_mapping",
            )
        )
        status = "fail"
    else:
        permissions = doc.get("permissions")

        if isinstance(permissions, str) and permissions in _OVERLY_PERMISSIVE:
            findings.append(
                Finding(
                    severity="error",
                    message=f"Top-level permissions uses overly permissive '{permissions}'",
                    path=".permissions",
                    rule_id="policy.github_actions.explicit_permissions.overly_permissive",
                )
            )
            status = "fail"
        elif isinstance(permissions, dict):
            # Explicit mapping — good
            pass
        elif permissions is None:
            findings.append(
                Finding(
                    severity="warning",
                    message="No explicit permissions key — GitHub defaults apply",
                    path=".permissions",
                    rule_id="policy.github_actions.explicit_permissions.missing",
                )
            )
        else:
            findings.append(
                Finding(
                    severity="error",
                    message=f"Unexpected permissions type: {type(permissions).__name__}",
                    path=".permissions",
                    rule_id="policy.github_actions.explicit_permissions.unexpected_type",
                )
            )
            status = "fail"

    return ValidatorResult(
        validator_id="policy.github_actions.explicit_permissions",
        validator_type="policy",
        status=status,
        findings=findings,
        target=contract_context.get("target_file"),
        executed_at=datetime.now(UTC),
    )
