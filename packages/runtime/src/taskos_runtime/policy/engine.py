"""PydanticPolicyEngine — register-and-evaluate policy rules in pure Python."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from taskos_contracts.models import PolicyResult

PolicyFunction = Callable[[dict[str, Any]], PolicyResult]

_DEFAULT_ENGINE: PydanticPolicyEngine | None = None


class PydanticPolicyEngine:
    """Python-native policy engine that maintains a registry of policy functions."""

    def __init__(self) -> None:
        self._rules: dict[str, PolicyFunction] = {}

    def register(self, policy_id: str, func: PolicyFunction) -> None:
        """Register a policy rule function by policy_id."""
        self._rules[policy_id] = func

    def evaluate(self, policy_id: str, input_data: dict[str, Any]) -> PolicyResult:
        """Evaluate the named policy against input_data."""
        rule = self._rules.get(policy_id)
        if rule is None:
            raise ValueError(f"Unknown policy: {policy_id}")
        return rule(input_data)


def get_default_engine() -> PydanticPolicyEngine:
    """Return the singleton default engine with all built-in rules registered."""
    global _DEFAULT_ENGINE
    if _DEFAULT_ENGINE is None:
        _DEFAULT_ENGINE = PydanticPolicyEngine()
        _register_builtin_rules(_DEFAULT_ENGINE)
    return _DEFAULT_ENGINE


def reset_default_engine() -> None:
    """Reset the singleton — used by tests."""
    global _DEFAULT_ENGINE
    _DEFAULT_ENGINE = None


def _register_builtin_rules(engine: PydanticPolicyEngine) -> None:
    """Register all built-in policy rules."""
    from taskos_runtime.policy.rules.github_actions import check_least_privilege_permissions

    engine.register("policy.github_actions.explicit_permissions", check_least_privilege_permissions)
