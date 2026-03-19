"""Tests for backend renderers (structured_llm and copilot_cli)."""

from __future__ import annotations

import pytest
from taskos_contracts.models.contract import TaskContract
from taskos_studio.renderers import copilot_cli, get_renderer, list_backends, render, structured_llm


class TestRendererRegistry:
    def test_list_backends(self) -> None:
        backends = list_backends()
        assert "structured_llm" in backends
        assert "copilot_cli" in backends

    def test_get_renderer_structured_llm(self) -> None:
        fn = get_renderer("structured_llm")
        assert fn is structured_llm.render

    def test_get_renderer_copilot_cli(self) -> None:
        fn = get_renderer("copilot_cli")
        assert fn is copilot_cli.render

    def test_get_renderer_unknown_raises(self) -> None:
        with pytest.raises(KeyError, match="No renderer registered"):
            get_renderer("nonexistent_backend")

    def test_render_convenience(self, demo_contract: TaskContract) -> None:
        result = render(demo_contract, "structured_llm")
        assert "system_prompt" in result


class TestStructuredLlmRenderer:
    def test_render_returns_expected_keys(self, demo_contract: TaskContract) -> None:
        result = structured_llm.render(demo_contract)
        assert "system_prompt" in result
        assert "response_format" in result
        assert "tool_definitions" in result
        assert "mcp_metadata" in result

    def test_system_prompt_contains_objective(self, demo_contract: TaskContract) -> None:
        result = structured_llm.render(demo_contract)
        assert "write-all" in result["system_prompt"]
        assert demo_contract.title in result["system_prompt"]

    def test_response_format_is_json_schema(self, demo_contract: TaskContract) -> None:
        result = structured_llm.render(demo_contract)
        rf = result["response_format"]
        assert rf["type"] == "json_schema"
        assert rf["json_schema"]["strict"] is True
        assert rf["json_schema"]["name"] == "task_result"

    def test_response_format_strict_mode(self, demo_contract: TaskContract) -> None:
        result = structured_llm.render(demo_contract)
        schema = result["response_format"]["json_schema"]["schema"]
        # Strict mode: additionalProperties false, all fields required
        assert schema.get("additionalProperties") is False
        assert "required" in schema

    def test_tool_definitions_match_allowlist(self, demo_contract: TaskContract) -> None:
        result = structured_llm.render(demo_contract)
        tool_names = [t["function"]["name"] for t in result["tool_definitions"]]
        assert "read_file" in tool_names
        assert "write_file" in tool_names
        assert "shell" in tool_names
        assert len(tool_names) == 3

    def test_tool_definitions_have_function_type(self, demo_contract: TaskContract) -> None:
        result = structured_llm.render(demo_contract)
        for defn in result["tool_definitions"]:
            assert defn["type"] == "function"
            assert "name" in defn["function"]

    def test_mcp_metadata_is_none_for_structured_llm(self, demo_contract: TaskContract) -> None:
        # The demo contract's structured_llm backend has no mcp_server
        result = structured_llm.render(demo_contract)
        assert result["mcp_metadata"] is None


class TestCopilotCliRenderer:
    def test_render_returns_expected_keys(self, demo_contract: TaskContract) -> None:
        result = copilot_cli.render(demo_contract)
        assert "prompt" in result
        assert "allow_tools" in result
        assert "deny_tools" in result
        assert "mcp_metadata" in result
        assert "post_validation" in result

    def test_prompt_contains_objective(self, demo_contract: TaskContract) -> None:
        result = copilot_cli.render(demo_contract)
        assert "write-all" in result["prompt"]

    def test_allow_tools_match_contract(self, demo_contract: TaskContract) -> None:
        result = copilot_cli.render(demo_contract)
        assert "read_file" in result["allow_tools"]
        assert "write_file" in result["allow_tools"]
        assert "shell" in result["allow_tools"]

    def test_deny_tools_from_backend_config(self, demo_contract: TaskContract) -> None:
        result = copilot_cli.render(demo_contract)
        # Demo contract has deny_tools in copilot_cli backend config
        assert "shell(git push)" in result["deny_tools"]
        assert "shell(rm)" in result["deny_tools"]

    def test_mcp_metadata_present(self, demo_contract: TaskContract) -> None:
        result = copilot_cli.render(demo_contract)
        # Demo contract has MCP server for copilot_cli
        assert result["mcp_metadata"] is not None
        assert result["mcp_metadata"]["mcp_server"] == "copilot-cli-mcp"

    def test_post_validation_has_checks(self, demo_contract: TaskContract) -> None:
        result = copilot_cli.render(demo_contract)
        pv = result["post_validation"]
        assert "yaml_parse" in pv["checks"]
        assert len(pv["hooks"]) == 3
