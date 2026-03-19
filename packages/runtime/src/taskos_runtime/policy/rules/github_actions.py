"""GitHub Actions least-privilege permissions policy rule."""

from __future__ import annotations

from typing import Any

import yaml
from taskos_contracts.models import Decision, Obligation, PolicyResult

_OVERLY_PERMISSIVE = {"write-all", "read-all"}


def check_least_privilege_permissions(input_data: dict[str, Any]) -> PolicyResult:
    """Check that a GitHub Actions workflow uses explicit per-scope permissions.

    Denies workflows with `permissions: write-all` or `permissions: read-all`.
    Allows workflows with explicit per-scope permission mappings.
    """
    workflow_text = input_data.get("workflow", "")
    if not workflow_text:
        return PolicyResult(
            decision=Decision.DENY,
            violations=["No workflow content provided"],
            obligations=[],
            policy_id="github-actions-least-privilege-v1",
            policy_version="0.1.0",
        )

    try:
        doc = yaml.safe_load(workflow_text)
    except yaml.YAMLError as exc:
        return PolicyResult(
            decision=Decision.DENY,
            violations=[f"Invalid YAML: {exc}"],
            obligations=[],
            policy_id="github-actions-least-privilege-v1",
            policy_version="0.1.0",
        )

    if not isinstance(doc, dict):
        return PolicyResult(
            decision=Decision.DENY,
            violations=["Workflow is not a YAML mapping"],
            obligations=[],
            policy_id="github-actions-least-privilege-v1",
            policy_version="0.1.0",
        )

    permissions = doc.get("permissions")

    # Case 1: permissions is an overly-permissive string
    if isinstance(permissions, str) and permissions in _OVERLY_PERMISSIVE:
        return PolicyResult(
            decision=Decision.DENY,
            violations=[f"Top-level permissions uses overly permissive '{permissions}'"],
            obligations=[
                Obligation(
                    action="replace_permissions",
                    target=".permissions",
                    description=f"Replace {permissions} with least-privilege contents:read",
                )
            ],
            policy_id="github-actions-least-privilege-v1",
            policy_version="0.1.0",
        )

    # Case 2: permissions is an explicit mapping — ALLOW
    if isinstance(permissions, dict):
        return PolicyResult(
            decision=Decision.ALLOW,
            violations=[],
            obligations=[],
            policy_id="github-actions-least-privilege-v1",
            policy_version="0.1.0",
        )

    # Case 3: no permissions key — warn but allow (GitHub defaults apply)
    if permissions is None:
        return PolicyResult(
            decision=Decision.ALLOW,
            violations=[],
            obligations=[
                Obligation(
                    action="add_permissions",
                    target=".permissions",
                    description="Consider adding explicit permissions to follow least-privilege principle",
                )
            ],
            policy_id="github-actions-least-privilege-v1",
            policy_version="0.1.0",
        )

    # Unexpected type
    return PolicyResult(
        decision=Decision.DENY,
        violations=[f"Unexpected permissions type: {type(permissions).__name__}"],
        obligations=[],
        policy_id="github-actions-least-privilege-v1",
        policy_version="0.1.0",
    )
