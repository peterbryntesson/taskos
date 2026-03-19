"""Recourse strategy registry — retry_with_tighter_constraints and escalate_to_human."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

RecourseStrategy = Callable[[dict[str, Any]], dict[str, Any]]

_STRATEGY_REGISTRY: dict[str, RecourseStrategy] = {}


def register_strategy(name: str, func: RecourseStrategy) -> None:
    """Register a recourse strategy function."""
    _STRATEGY_REGISTRY[name] = func


def get_strategy(name: str) -> RecourseStrategy | None:
    """Look up a registered strategy by name."""
    return _STRATEGY_REGISTRY.get(name)


def retry_with_tighter_constraints(context: dict[str, Any]) -> dict[str, Any]:
    """Add constraint text from validation failures to the instruction pack."""
    constraints = context.get("constraints", [])
    findings = context.get("findings", [])
    for finding in findings:
        constraints.append(finding.get("message", ""))
    return {"action": "retry", "constraints": constraints}


def escalate_to_human(context: dict[str, Any]) -> dict[str, Any]:
    """Signal that human intervention is required."""
    return {"action": "escalate", "reason": context.get("reason", "Unresolved validation failure")}


# Register built-in strategies
register_strategy("retry_with_tighter_constraints", retry_with_tighter_constraints)
register_strategy("escalate_to_human", escalate_to_human)
