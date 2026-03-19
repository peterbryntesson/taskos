"""Contract normalization and schema validation."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from taskos_contracts.models.contract import BackendTarget, TaskContract, ToolPermission
from taskos_contracts.schema_loader import validate_instance


def normalize(contract: TaskContract | dict[str, Any]) -> TaskContract:
    """Validate and normalize a TaskContract against the canonical schema.

    Accepts either a TaskContract instance or a raw dict. Performs JSON Schema
    validation then normalizes fields to canonical form.

    Args:
        contract: A TaskContract instance or dict to validate and normalize.

    Returns:
        A validated, normalized TaskContract instance.

    Raises:
        jsonschema.ValidationError: When the contract does not conform to the schema.
        pydantic.ValidationError: When the normalized data fails Pydantic validation.
    """
    if isinstance(contract, TaskContract):
        data = contract.model_dump(mode="json", exclude_none=True)
        # Fix Pydantic field name to JSON Schema name mismatch
        _fix_field_names(data)
    else:
        data = contract

    # Validate against JSON Schema
    validate_instance(data, "task-contract.schema.json")

    # Normalize metadata.created_at to ISO 8601 with timezone
    _normalize_created_at(data)

    # Normalize permissions.tools entries to consistent format
    _normalize_tool_permissions(data)

    # Normalize execution.backend_targets to canonical BackendTarget objects
    _normalize_backend_targets(data)

    # Re-validate after normalization
    validate_instance(data, "task-contract.schema.json")

    return TaskContract.model_validate_json(json.dumps(data))


def _normalize_created_at(data: dict[str, Any]) -> None:
    """Ensure metadata.created_at is ISO 8601 with timezone."""
    metadata = data.get("metadata", {})
    created_at = metadata.get("created_at")
    if created_at is None:
        return

    if isinstance(created_at, str):
        dt = datetime.fromisoformat(created_at)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        metadata["created_at"] = dt.isoformat()
    elif isinstance(created_at, datetime):
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=UTC)
        metadata["created_at"] = created_at.isoformat()


def _normalize_tool_permissions(data: dict[str, Any]) -> None:
    """Ensure permissions.tools entries are consistently formatted."""
    permissions = data.get("permissions", {})
    tools = permissions.get("tools", [])
    normalized: list[str | dict[str, Any]] = []
    for tool in tools:
        if isinstance(tool, str):
            normalized.append(tool)
        elif isinstance(tool, dict):
            if "name" not in tool:
                raise ValueError(f"Tool permission object missing 'name' field: {tool}")
            # Rename input_schema to inputSchema for JSON Schema compliance
            clean = _python_to_json_tool(tool)
            normalized.append(clean)
        elif isinstance(tool, ToolPermission):
            d = tool.model_dump(mode="json", exclude_none=True)
            normalized.append(_python_to_json_tool(d))
        else:
            raise ValueError(f"Unexpected tool permission type: {type(tool)}")
    permissions["tools"] = normalized


def _fix_field_names(data: dict[str, Any]) -> None:
    """Fix Pydantic field names to match JSON Schema property names."""
    # Fix permissions.tools: input_schema -> inputSchema
    permissions = data.get("permissions", {})
    tools = permissions.get("tools", [])
    fixed_tools: list[str | dict[str, Any]] = []
    for tool in tools:
        if isinstance(tool, dict):
            fixed_tools.append(_python_to_json_tool(tool))
        else:
            fixed_tools.append(tool)
    permissions["tools"] = fixed_tools


def _python_to_json_tool(tool: dict[str, Any]) -> dict[str, Any]:
    """Convert a tool permission dict from Python naming to JSON Schema naming."""
    result: dict[str, Any] = {}
    for key, value in tool.items():
        if key == "input_schema":
            if value is not None:
                result["inputSchema"] = value
        else:
            result[key] = value
    return result


def _normalize_backend_targets(data: dict[str, Any]) -> None:
    """Normalize execution.backend_targets to consistent format."""
    execution = data.get("execution", {})
    targets = execution.get("backend_targets", [])
    normalized: list[str | dict[str, Any]] = []
    for target in targets:
        if isinstance(target, str):
            normalized.append(target)
        elif isinstance(target, dict):
            if "backend" not in target:
                raise ValueError(f"Backend target object missing 'backend' field: {target}")
            normalized.append(target)
        elif isinstance(target, BackendTarget):
            normalized.append(target.model_dump(mode="json", exclude_none=True))
        else:
            raise ValueError(f"Unexpected backend target type: {type(target)}")
    execution["backend_targets"] = normalized
