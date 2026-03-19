"""Executor abstraction — protocol + implementations for task execution."""

from __future__ import annotations

from typing import Any, Protocol

from taskos_contracts.models import TaskContract

_CURRENT_EXECUTOR: Executor | None = None


class Executor(Protocol):
    """Protocol for task executors — swappable without runtime code changes."""

    async def execute(self, instruction_pack: dict[str, Any], contract: TaskContract) -> dict[str, Any]: ...


class SeededMockExecutor:
    """Test executor — returns pre-configured responses based on attempt count.

    For the demo: attempt 1 returns the bad candidate (write-all),
    attempt 2 returns the good candidate (contents: read).
    """

    def __init__(self, responses: list[dict[str, Any]]) -> None:
        self._responses = responses
        self._call_count = 0

    async def execute(self, instruction_pack: dict[str, Any], contract: TaskContract) -> dict[str, Any]:
        idx = min(self._call_count, len(self._responses) - 1)
        self._call_count += 1
        return self._responses[idx]


def set_executor(executor: Executor) -> None:
    """Set the global executor instance."""
    global _CURRENT_EXECUTOR
    _CURRENT_EXECUTOR = executor


def get_executor() -> Executor:
    """Get the current executor, raising if none configured."""
    if _CURRENT_EXECUTOR is None:
        raise RuntimeError("No executor configured — call set_executor() first")
    return _CURRENT_EXECUTOR


def reset_executor() -> None:
    """Reset executor — used by tests."""
    global _CURRENT_EXECUTOR
    _CURRENT_EXECUTOR = None
