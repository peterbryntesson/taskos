"""Tests for contract normalization and schema validation."""

from __future__ import annotations

from typing import Any

import jsonschema
import pytest
from taskos_contracts.models.contract import TaskContract
from taskos_studio.normalize import normalize


class TestNormalize:
    def test_normalize_valid_contract_data(self, demo_contract_data: dict) -> None:
        result = normalize(demo_contract_data)
        assert isinstance(result, TaskContract)

    def test_normalize_valid_contract_model(self, demo_contract: TaskContract) -> None:
        result = normalize(demo_contract)
        assert isinstance(result, TaskContract)
        assert result.contract_id == demo_contract.contract_id

    def test_normalize_preserves_tool_permissions(self, demo_contract: TaskContract) -> None:
        result = normalize(demo_contract)
        # Should have 3 tools: read_file, write_file, shell (ToolPermission)
        assert len(result.permissions.tools) == 3

    def test_normalize_preserves_backend_targets(self, demo_contract: TaskContract) -> None:
        result = normalize(demo_contract)
        assert len(result.execution.backend_targets) == 2

    def test_normalize_invalid_contract_raises(self) -> None:
        invalid: dict[str, Any] = {"contract_version": "0.1.0"}
        with pytest.raises(jsonschema.ValidationError):
            normalize(invalid)

    def test_normalize_created_at_without_timezone(self, demo_contract_data: dict) -> None:
        # Strip timezone info to test normalization
        demo_contract_data["metadata"]["created_at"] = "2026-03-19T00:00:00"
        result = normalize(demo_contract_data)
        # Should have normalized to include timezone
        assert result.metadata.created_at.tzinfo is not None

    def test_normalize_tool_permission_missing_name_raises(self, demo_contract_data: dict) -> None:
        demo_contract_data["permissions"]["tools"].append({"description": "no name"})
        with pytest.raises(jsonschema.ValidationError, match="'name' is a required property"):
            normalize(demo_contract_data)
