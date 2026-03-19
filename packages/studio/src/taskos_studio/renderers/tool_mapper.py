"""Tool permission mapping utility for MCP-aware rendering."""

from __future__ import annotations

from typing import Any

from taskos_contracts.models.contract import BackendTarget, ToolPermission


class ToolMapper:
    """Maps and filters tool permissions from contract format to canonical form.

    Handles both string shorthand ("read_file") and ToolPermission objects,
    normalizing to a consistent internal representation.
    """

    def __init__(self, tools: list[str | ToolPermission | dict[str, Any]]) -> None:
        self._canonical: list[ToolPermission] = []
        for tool in tools:
            self._canonical.append(_to_tool_permission(tool))

    @property
    def canonical_tools(self) -> list[ToolPermission]:
        """All tools in canonical ToolPermission form."""
        return list(self._canonical)

    def allowed_names(self) -> list[str]:
        """Return sorted list of allowed tool names."""
        return sorted(tp.name for tp in self._canonical)

    def get_schema(self, name: str) -> dict[str, Any] | None:
        """Look up a tool's inputSchema by name. Returns None if not found."""
        for tp in self._canonical:
            if tp.name == name:
                return tp.input_schema
        return None

    def is_allowed(self, name: str) -> bool:
        """Check whether a tool name is in the allowlist."""
        return any(tp.name == name for tp in self._canonical)

    def validate_invocation(self, name: str) -> None:
        """Validate that a tool invocation is permitted.

        Raises:
            PermissionError: If the tool is not in the allowlist.
        """
        if not self.is_allowed(name):
            raise PermissionError(f"Tool '{name}' is not in the contract allowlist. Allowed: {self.allowed_names()}")

    def filter_mcp_tools(self, discovered_tools: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Filter a list of discovered MCP tools against the contract allowlist.

        Args:
            discovered_tools: List of MCP tool descriptors (each must have a "name" key).

        Returns:
            Only those tools whose name appears in the contract allowlist.
        """
        allowed = set(self.allowed_names())
        return [t for t in discovered_tools if t.get("name") in allowed]


def resolve_backend_targets(
    targets: list[str | BackendTarget | dict[str, Any]],
) -> list[BackendTarget]:
    """Normalize a list of backend target entries into canonical BackendTarget objects."""
    result: list[BackendTarget] = []
    for target in targets:
        if isinstance(target, str):
            result.append(BackendTarget(backend=target))
        elif isinstance(target, BackendTarget):
            result.append(target)
        elif isinstance(target, dict):
            result.append(BackendTarget.model_validate(target))
        else:
            raise ValueError(f"Unexpected backend target type: {type(target)}")
    return result


def _to_tool_permission(tool: str | ToolPermission | dict[str, Any]) -> ToolPermission:
    """Convert a tool entry to canonical ToolPermission form."""
    if isinstance(tool, str):
        return ToolPermission(name=tool)
    if isinstance(tool, ToolPermission):
        return tool
    if isinstance(tool, dict):
        return ToolPermission.model_validate(tool)
    raise ValueError(f"Unexpected tool type: {type(tool)}")
