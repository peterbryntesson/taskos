"""Tests for validators — yaml_parse, allowed_paths, explicit_permissions."""

from __future__ import annotations

from conftest import EXPECTED_WORKFLOW, SEED_WORKFLOW
from taskos_runtime.validators.allowed_paths import validate_allowed_paths
from taskos_runtime.validators.github_actions import validate_explicit_permissions
from taskos_runtime.validators.yaml_parse import validate_yaml_parse


class TestYamlParseValidator:
    def test_valid_yaml_passes(self) -> None:
        result = validate_yaml_parse(
            {"workflow_content": EXPECTED_WORKFLOW},
            {"target_file": "demo-ci.yml"},
        )
        assert result.status == "pass"
        assert len(result.findings) == 0

    def test_empty_content_fails(self) -> None:
        result = validate_yaml_parse({"workflow_content": ""}, {"target_file": "demo-ci.yml"})
        assert result.status == "fail"

    def test_invalid_yaml_fails(self) -> None:
        result = validate_yaml_parse({"workflow_content": "{{bad"}, {"target_file": "demo-ci.yml"})
        assert result.status == "fail"

    def test_non_mapping_fails(self) -> None:
        result = validate_yaml_parse({"workflow_content": "- item1\n- item2"}, {"target_file": "demo-ci.yml"})
        assert result.status == "fail"


class TestAllowedPathsValidator:
    def test_in_bounds_passes(self) -> None:
        result = validate_allowed_paths(
            {"modified_files": [".github/workflows/demo-ci.yml"]},
            {"write_targets": [".github/workflows/demo-ci.yml"]},
        )
        assert result.status == "pass"

    def test_out_of_bounds_fails(self) -> None:
        result = validate_allowed_paths(
            {"modified_files": [".github/workflows/demo-ci.yml", "src/main.py"]},
            {"write_targets": [".github/workflows/demo-ci.yml"]},
        )
        assert result.status == "fail"
        assert any("src/main.py" in f.message for f in result.findings)

    def test_no_modifications_passes(self) -> None:
        result = validate_allowed_paths(
            {"modified_files": []},
            {"write_targets": [".github/workflows/demo-ci.yml"]},
        )
        assert result.status == "pass"


class TestExplicitPermissionsValidator:
    def test_seed_fixture_fails(self) -> None:
        """Seed with write-all should FAIL validation."""
        result = validate_explicit_permissions(
            {"workflow_content": SEED_WORKFLOW},
            {"target_file": "demo-ci.yml"},
        )
        assert result.status == "fail"
        assert any(f.severity == "error" for f in result.findings)

    def test_expected_fixture_passes(self) -> None:
        """Expected with explicit permissions should PASS."""
        result = validate_explicit_permissions(
            {"workflow_content": EXPECTED_WORKFLOW},
            {"target_file": "demo-ci.yml"},
        )
        assert result.status == "pass"

    def test_no_content_fails(self) -> None:
        result = validate_explicit_permissions({"workflow_content": ""}, {"target_file": "demo-ci.yml"})
        assert result.status == "fail"

    def test_result_serializes(self) -> None:
        result = validate_explicit_permissions(
            {"workflow_content": SEED_WORKFLOW},
            {"target_file": "demo-ci.yml"},
        )
        data = result.model_dump(mode="json")
        assert data["validator_id"] == "policy.github_actions.explicit_permissions"
