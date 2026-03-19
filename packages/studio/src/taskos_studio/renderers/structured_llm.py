"""Structured LLM backend renderer — produces strict JSON Schema output payloads."""

from __future__ import annotations

from typing import Any

from taskos_contracts.models.contract import TaskContract

from taskos_studio.renderers.tool_mapper import ToolMapper, resolve_backend_targets


def render(contract: TaskContract) -> dict[str, Any]:
    """Render a TaskContract into an OpenAI-compatible structured output instruction pack.

    Returns a dict with keys:
        - system_prompt: str — Derived from contract intent, scope, and permission boundaries.
        - response_format: dict — OpenAI structured outputs config with type "json_schema".
        - tool_definitions: list[dict] — Filtered by permissions.tools allowlist.
        - mcp_metadata: dict | None — MCP connection info when backend declares mcp_server.
    """
    mapper = ToolMapper(contract.permissions.tools)
    backends = resolve_backend_targets(contract.execution.backend_targets)

    # Find structured_llm backend target
    mcp_metadata = None
    for bt in backends:
        if bt.backend == "structured_llm":
            if bt.mcp_server:
                mcp_metadata = {
                    "mcp_server": bt.mcp_server,
                    "mcp_server_config": bt.mcp_server_config,
                }
            break

    system_prompt = _build_system_prompt(contract)
    response_format = _build_response_format(contract)
    tool_definitions = _build_tool_definitions(mapper)

    return {
        "system_prompt": system_prompt,
        "response_format": response_format,
        "tool_definitions": tool_definitions,
        "mcp_metadata": mcp_metadata,
    }


def _build_system_prompt(contract: TaskContract) -> str:
    """Build a system prompt from the contract's intent, scope, and permissions."""
    lines = [
        f"# Task: {contract.title}",
        "",
        f"## Objective\n{contract.intent.objective}",
        "",
        f"## Definition of Done\n{contract.intent.definition_of_done}",
        "",
        "## Scope",
        f"- In bounds: {', '.join(contract.scope.in_bounds)}",
        f"- Out of bounds: {', '.join(contract.scope.out_of_bounds)}",
        f"- Write targets: {', '.join(contract.scope.write_targets)}",
        "",
        "## Constraints",
        f"- Network access: {'allowed' if contract.permissions.network else 'denied'}",
        f"- Side effects: {', '.join(contract.permissions.side_effects)}",
        f"- Autonomy mode: {contract.delegation_policy.autonomy_mode}",
        f"- Max steps: {contract.budget.max_steps}",
        f"- Max runtime: {contract.budget.max_runtime_seconds}s",
    ]
    return "\n".join(lines)


def _build_response_format(contract: TaskContract) -> dict[str, Any]:
    """Build the OpenAI structured outputs response_format configuration."""
    schema = _apply_strict_mode(dict(contract.outputs.result_schema))
    return {
        "type": "json_schema",
        "json_schema": {
            "name": "task_result",
            "strict": True,
            "schema": schema,
        },
    }


def _build_tool_definitions(mapper: ToolMapper) -> list[dict[str, Any]]:
    """Build tool definitions from the contract's allowed tools."""
    definitions: list[dict[str, Any]] = []
    for tp in mapper.canonical_tools:
        defn: dict[str, Any] = {"type": "function", "function": {"name": tp.name}}
        if tp.description:
            defn["function"]["description"] = tp.description
        if tp.input_schema:
            defn["function"]["parameters"] = _apply_strict_mode(dict(tp.input_schema))
        definitions.append(defn)
    return definitions


def _apply_strict_mode(schema: dict[str, Any]) -> dict[str, Any]:
    """Apply OpenAI Structured Outputs strict mode constraints to a JSON Schema.

    Constraints:
    - Root must be type "object"
    - All object fields listed in "required"
    - "additionalProperties": false on all objects
    - Nullable unions for optional fields (not applied automatically here)
    """
    result = dict(schema)
    if result.get("type") == "object":
        result["additionalProperties"] = False

        props = result.get("properties", {})
        # Make all properties required
        result["required"] = list(props.keys())

        # Recurse into nested objects
        for key, prop_schema in props.items():
            if isinstance(prop_schema, dict):
                props[key] = _apply_strict_mode(prop_schema)

    return result
