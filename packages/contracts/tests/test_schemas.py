"""Tests for JSON Schema loading and validation."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest
from taskos_contracts.schema_loader import list_schemas, load_schema, validate_instance

EXPECTED_SCHEMAS = [
    "evidence-manifest.schema.json",
    "policy-decision.schema.json",
    "recourse-event.schema.json",
    "runtime-request.schema.json",
    "task-contract.schema.json",
    "validator-result.schema.json",
]
PACKAGE_ROOT = Path(__file__).resolve().parents[1]


class TestSchemaLoading:
    def test_list_schemas_returns_all(self) -> None:
        schemas = list_schemas()
        assert schemas == EXPECTED_SCHEMAS

    @pytest.mark.parametrize("schema_name", EXPECTED_SCHEMAS)
    def test_schema_loads_and_has_required_fields(self, schema_name: str) -> None:
        schema = load_schema(schema_name)
        assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
        assert "$id" in schema
        assert schema["type"] == "object"

    @pytest.mark.parametrize("schema_name", EXPECTED_SCHEMAS)
    def test_schema_is_valid_json_schema(self, schema_name: str) -> None:
        schema = load_schema(schema_name)
        jsonschema.Draft202012Validator.check_schema(schema)

    def test_built_wheel_loads_schemas_from_packaged_resources(self, tmp_path: Path) -> None:
        subprocess.run(
            ["uv", "build", str(PACKAGE_ROOT), "--out-dir", str(tmp_path)],
            check=True,
            capture_output=True,
            text=True,
        )

        wheel_path = next(tmp_path.glob("*.whl"))
        env = os.environ.copy()
        pythonpath = env.get("PYTHONPATH")
        env["PYTHONPATH"] = str(wheel_path) if not pythonpath else os.pathsep.join([str(wheel_path), pythonpath])

        script = "\n".join(
            [
                "import json",
                "import taskos_contracts.schema_loader as schema_loader",
                'schema = schema_loader.load_schema("task-contract.schema.json")',
                "print(json.dumps({",
                '    "module_file": schema_loader.__file__,',
                '    "schemas": schema_loader.list_schemas(),',
                '    "title": schema["title"],',
                "}))",
            ]
        )
        result = subprocess.run(
            [sys.executable, "-c", script],
            check=True,
            capture_output=True,
            text=True,
            cwd=tmp_path,
            env=env,
        )

        payload = json.loads(result.stdout)
        assert ".whl" in payload["module_file"]
        assert payload["schemas"] == EXPECTED_SCHEMAS
        assert payload["title"] == "Task Contract"


class TestDemoContractValidation:
    def test_demo_contract_validates_against_schema(self, demo_contract: dict) -> None:
        validate_instance(demo_contract, "task-contract.schema.json")

    def test_demo_contract_has_correct_id(self, demo_contract: dict) -> None:
        assert demo_contract["contract_id"] == "demo_workflow_hardening_001"

    def test_demo_contract_has_mcp_tool_objects(self, demo_contract: dict) -> None:
        tools = demo_contract["permissions"]["tools"]
        string_tools = [t for t in tools if isinstance(t, str)]
        object_tools = [t for t in tools if isinstance(t, dict)]
        assert len(string_tools) >= 1
        assert len(object_tools) >= 1
        assert object_tools[0]["name"] == "shell"

    def test_demo_contract_has_backend_targets(self, demo_contract: dict) -> None:
        targets = demo_contract["execution"]["backend_targets"]
        assert "structured_llm" in targets
        object_targets = [t for t in targets if isinstance(t, dict)]
        assert len(object_targets) >= 1
        assert object_targets[0]["backend"] == "copilot_cli"
        assert "mcp_server" in object_targets[0]

    def test_demo_contract_has_fixtures(self, demo_contract: dict) -> None:
        fixtures = demo_contract["fixtures"]
        assert fixtures["target_file"] == ".github/workflows/demo-ci.yml"

    def test_demo_contract_has_approval_checkpoint(self, demo_contract: dict) -> None:
        checkpoints = demo_contract["approvals"]["checkpoints"]
        assert len(checkpoints) == 1
        assert checkpoints[0]["id"] == "approval.pre_apply_patch"

    def test_invalid_contract_raises(self) -> None:
        with pytest.raises(jsonschema.ValidationError):
            validate_instance({"contract_id": "bad"}, "task-contract.schema.json")
