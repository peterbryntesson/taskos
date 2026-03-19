"""Tests for recourse strategies."""

from __future__ import annotations

from taskos_runtime.recourse import (
    escalate_to_human,
    get_strategy,
    retry_with_tighter_constraints,
)


class TestRecourseStrategies:
    def test_retry_with_tighter_constraints(self) -> None:
        context = {
            "constraints": ["must use explicit permissions"],
            "findings": [{"message": "write-all detected", "severity": "error"}],
        }
        result = retry_with_tighter_constraints(context)
        assert result["action"] == "retry"
        assert "write-all detected" in result["constraints"]

    def test_escalate_to_human(self) -> None:
        context = {"reason": "Cannot resolve validation failure"}
        result = escalate_to_human(context)
        assert result["action"] == "escalate"
        assert "Cannot resolve" in result["reason"]

    def test_strategy_registry_lookup(self) -> None:
        assert get_strategy("retry_with_tighter_constraints") is not None
        assert get_strategy("escalate_to_human") is not None
        assert get_strategy("nonexistent") is None
