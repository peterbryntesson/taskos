"""Renderer registry — maps backend names to renderer functions."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from taskos_contracts.models.contract import TaskContract

from taskos_studio.renderers import copilot_cli, structured_llm

RenderFn = Callable[[TaskContract], dict[str, Any]]

_RENDERERS: dict[str, RenderFn] = {
    "structured_llm": structured_llm.render,
    "copilot_cli": copilot_cli.render,
}


def get_renderer(backend: str) -> RenderFn:
    """Look up a renderer function by backend name.

    Raises:
        KeyError: If the backend name is not registered.
    """
    if backend not in _RENDERERS:
        raise KeyError(f"No renderer registered for backend '{backend}'. Available: {list_backends()}")
    return _RENDERERS[backend]


def list_backends() -> list[str]:
    """Return sorted list of registered backend names."""
    return sorted(_RENDERERS.keys())


def render(contract: TaskContract, backend: str) -> dict[str, Any]:
    """Convenience function: look up and invoke the renderer for a backend."""
    return get_renderer(backend)(contract)
