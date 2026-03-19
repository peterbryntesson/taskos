"""Validator runner — executes all hooks from the contract against candidate output."""

from __future__ import annotations

from taskos_contracts.models import ValidatorResult

from taskos_runtime.state import RuntimeState
from taskos_runtime.validators.allowed_paths import validate_allowed_paths
from taskos_runtime.validators.github_actions import validate_explicit_permissions
from taskos_runtime.validators.yaml_parse import validate_yaml_parse

# Registry mapping validator hook IDs to their implementation functions
_VALIDATOR_REGISTRY: dict[str, callable] = {
    "yaml.parse": validate_yaml_parse,
    "policy.allowed_paths_only": validate_allowed_paths,
    "policy.github_actions.explicit_permissions": validate_explicit_permissions,
}


def run_validators(state: RuntimeState) -> list[ValidatorResult]:
    """Run all validator hooks from the contract against the current candidate output."""
    contract = state.contract
    results: list[ValidatorResult] = []

    candidate_output = state.candidate_output or {}

    contract_context = {
        "target_file": contract.fixtures.target_file,
        "write_targets": contract.scope.write_targets,
        "contract_id": contract.contract_id,
    }

    for hook in contract.validation.hooks:
        validator_fn = _VALIDATOR_REGISTRY.get(hook.id)
        if validator_fn is None:
            # Skip unknown validators
            continue
        result = validator_fn(candidate_output, contract_context)
        results.append(result)

    return results
