"""Tests for MCP-aware tool permission mapping."""

from __future__ import annotations

import pytest
from taskos_contracts.models.contract import BackendTarget, ToolPermission
from taskos_studio.renderers.tool_mapper import ToolMapper, resolve_backend_targets


class TestToolMapper:
    def test_string_and_dict_produce_identical_canonical_form(self) -> None:
        mapper_str = ToolMapper(["write"])
        mapper_dict = ToolMapper([{"name": "write"}])
        assert mapper_str.allowed_names() == mapper_dict.allowed_names()

    def test_allowed_names_returns_sorted(self) -> None:
        mapper = ToolMapper(["write_file", "read_file", "shell"])
        assert mapper.allowed_names() == ["read_file", "shell", "write_file"]

    def test_is_allowed_true(self) -> None:
        mapper = ToolMapper(["read_file", "write_file"])
        assert mapper.is_allowed("read_file") is True

    def test_is_allowed_false(self) -> None:
        mapper = ToolMapper(["read_file", "write_file"])
        assert mapper.is_allowed("delete_file") is False

    def test_validate_invocation_allowed(self) -> None:
        mapper = ToolMapper(["read_file"])
        mapper.validate_invocation("read_file")  # Should not raise

    def test_validate_invocation_denied(self) -> None:
        mapper = ToolMapper(["read_file"])
        with pytest.raises(PermissionError, match="not in the contract allowlist"):
            mapper.validate_invocation("delete_file")

    def test_get_schema_found(self) -> None:
        schema = {"type": "object", "properties": {"command": {"type": "string"}}}
        mapper = ToolMapper([ToolPermission(name="shell", input_schema=schema)])
        assert mapper.get_schema("shell") == schema

    def test_get_schema_not_found(self) -> None:
        mapper = ToolMapper(["read_file"])
        assert mapper.get_schema("nonexistent") is None

    def test_get_schema_string_tool_returns_none(self) -> None:
        mapper = ToolMapper(["read_file"])
        assert mapper.get_schema("read_file") is None

    def test_filter_mcp_tools(self) -> None:
        mapper = ToolMapper(["read_file", "write_file"])
        discovered = [
            {"name": "read_file", "description": "Read a file"},
            {"name": "write_file", "description": "Write a file"},
            {"name": "delete_file", "description": "Delete a file"},
        ]
        filtered = mapper.filter_mcp_tools(discovered)
        assert len(filtered) == 2
        names = {t["name"] for t in filtered}
        assert names == {"read_file", "write_file"}

    def test_filter_mcp_tools_empty_allowlist(self) -> None:
        mapper = ToolMapper([])
        discovered = [{"name": "read_file"}]
        assert mapper.filter_mcp_tools(discovered) == []

    def test_canonical_tools_returns_tool_permissions(self) -> None:
        mapper = ToolMapper(["read_file", ToolPermission(name="shell")])
        for tp in mapper.canonical_tools:
            assert isinstance(tp, ToolPermission)
        assert len(mapper.canonical_tools) == 2

    def test_mixed_tools_from_demo_contract(self, demo_contract_data: dict) -> None:
        tools = demo_contract_data["permissions"]["tools"]
        mapper = ToolMapper(tools)
        assert "read_file" in mapper.allowed_names()
        assert "write_file" in mapper.allowed_names()
        assert "shell" in mapper.allowed_names()


class TestResolveBackendTargets:
    def test_string_target(self) -> None:
        targets = resolve_backend_targets(["structured_llm"])
        assert len(targets) == 1
        assert targets[0].backend == "structured_llm"
        assert targets[0].mcp_server is None

    def test_dict_target(self) -> None:
        targets = resolve_backend_targets([{"backend": "copilot_cli", "mcp_server": "test-mcp"}])
        assert targets[0].backend == "copilot_cli"
        assert targets[0].mcp_server == "test-mcp"

    def test_backend_target_instance(self) -> None:
        bt = BackendTarget(backend="structured_llm")
        targets = resolve_backend_targets([bt])
        assert targets[0] is bt

    def test_mixed_targets(self) -> None:
        targets = resolve_backend_targets(
            [
                "structured_llm",
                {"backend": "copilot_cli", "mcp_server": "test"},
            ]
        )
        assert len(targets) == 2
        assert targets[0].backend == "structured_llm"
        assert targets[1].backend == "copilot_cli"
