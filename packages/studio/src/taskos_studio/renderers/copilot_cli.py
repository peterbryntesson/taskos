"""Copilot CLI backend renderer — produces prompt and tool allow/deny flags."""

from __future__ import annotations

from typing import Any

from taskos_contracts.models.contract import TaskContract

from taskos_studio.renderers.tool_mapper import ToolMapper, resolve_backend_targets


def render(contract: TaskContract) -> dict[str, Any]:
    """Render a TaskContract into a Copilot CLI instruction pack.

    Returns a dict with keys:
        - prompt: str — Derived from contract intent and scope.
        - allow_tools: list[str] — --allow-tool flags for each permitted tool.
        - deny_tools: list[str] — --deny-tool flags for out-of-bounds tools.
        - mcp_metadata: dict | None — MCP connection info when backend declares mcp_server.
        - post_validation: dict — Post-execution validation expectations.
    """
    mapper = ToolMapper(contract.permissions.tools)
    backends = resolve_backend_targets(contract.execution.backend_targets)

    # Find copilot_cli backend target and extract MCP metadata and deny list
    mcp_metadata = None
    backend_deny_tools: list[str] = []
    for bt in backends:
        if bt.backend == "copilot_cli":
            if bt.mcp_server:
                mcp_metadata = {
                    "mcp_server": bt.mcp_server,
                    "mcp_server_config": bt.mcp_server_config,
                }
            if bt.mcp_server_config:
                backend_deny_tools = bt.mcp_server_config.get("deny_tools", [])
            break

    prompt = _build_prompt(contract)
    allow_tools = mapper.allowed_names()
    deny_tools = sorted(set(backend_deny_tools))

    post_validation = _build_post_validation(contract)

    return {
        "prompt": prompt,
        "allow_tools": allow_tools,
        "deny_tools": deny_tools,
        "mcp_metadata": mcp_metadata,
        "post_validation": post_validation,
    }


def _build_prompt(contract: TaskContract) -> str:
    """Build a Copilot CLI prompt from the contract."""
    lines = [
        contract.intent.objective,
        "",
        f"Definition of done: {contract.intent.definition_of_done}",
        "",
        "Scope:",
        f"  In bounds: {', '.join(contract.scope.in_bounds)}",
        f"  Out of bounds: {', '.join(contract.scope.out_of_bounds)}",
        f"  Write targets: {', '.join(contract.scope.write_targets)}",
    ]
    if contract.inputs.artifacts:
        lines.extend(["", "Input artifacts:"])
        for artifact in contract.inputs.artifacts:
            lines.append(f"  - {artifact}")
    return "\n".join(lines)


def _build_post_validation(contract: TaskContract) -> dict[str, Any]:
    """Build post-execution validation expectations."""
    return {
        "checks": contract.validation.checks,
        "fail_on": contract.validation.fail_on,
        "hooks": [
            {
                "id": hook.id,
                "kind": hook.kind,
                "entrypoint": hook.entrypoint,
                "target": hook.target,
                "severity": hook.severity,
            }
            for hook in contract.validation.hooks
        ],
    }
