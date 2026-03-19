"""Tests for the policy engine and GitHub Actions rule."""

from __future__ import annotations

from conftest import EXPECTED_WORKFLOW, SEED_WORKFLOW
from taskos_contracts.models import Decision
from taskos_runtime.policy.engine import PydanticPolicyEngine
from taskos_runtime.policy.rules.github_actions import check_least_privilege_permissions


class TestGitHubActionsPolicy:
    """Test the GitHub Actions least-privilege permissions policy rule."""

    def test_seed_fixture_denied(self) -> None:
        """Seed fixture with write-all should be DENY."""
        result = check_least_privilege_permissions({"workflow": SEED_WORKFLOW})
        assert result.decision == Decision.DENY
        assert len(result.violations) == 1
        assert "write-all" in result.violations[0]
        assert len(result.obligations) == 1
        assert result.obligations[0].action == "replace_permissions"

    def test_expected_fixture_allowed(self) -> None:
        """Expected fixture with explicit permissions should be ALLOW."""
        result = check_least_privilege_permissions({"workflow": EXPECTED_WORKFLOW})
        assert result.decision == Decision.ALLOW
        assert len(result.violations) == 0

    def test_empty_workflow_denied(self) -> None:
        """Empty workflow content should be DENY."""
        result = check_least_privilege_permissions({"workflow": ""})
        assert result.decision == Decision.DENY

    def test_invalid_yaml_denied(self) -> None:
        """Invalid YAML should be DENY."""
        result = check_least_privilege_permissions({"workflow": "{{invalid"})
        assert result.decision == Decision.DENY

    def test_no_permissions_key_allowed(self) -> None:
        """Workflow without permissions key should ALLOW (GitHub defaults)."""
        workflow = "name: CI\non: push\njobs:\n  build:\n    runs-on: ubuntu-latest\n"
        result = check_least_privilege_permissions({"workflow": workflow})
        assert result.decision == Decision.ALLOW

    def test_read_all_denied(self) -> None:
        """permissions: read-all should be DENY."""
        result = check_least_privilege_permissions({"workflow": "name: CI\npermissions: read-all\n"})
        assert result.decision == Decision.DENY

    def test_policy_result_serializes(self) -> None:
        """PolicyResult should serialize to valid JSON."""
        result = check_least_privilege_permissions({"workflow": SEED_WORKFLOW})
        data = result.model_dump(mode="json")
        assert data["decision"] == "deny"
        assert isinstance(data["obligations"], list)


class TestPydanticPolicyEngine:
    """Test the PydanticPolicyEngine register/evaluate mechanism."""

    def test_evaluate_registered_rule(self) -> None:
        engine = PydanticPolicyEngine()
        engine.register("policy.github_actions.explicit_permissions", check_least_privilege_permissions)
        result = engine.evaluate("policy.github_actions.explicit_permissions", {"workflow": SEED_WORKFLOW})
        assert result.decision == Decision.DENY

    def test_evaluate_unknown_policy_raises(self) -> None:
        engine = PydanticPolicyEngine()
        import pytest

        with pytest.raises(ValueError, match="Unknown policy"):
            engine.evaluate("nonexistent", {})

    def test_default_engine_has_github_actions_rule(self) -> None:
        from taskos_runtime.policy.engine import get_default_engine, reset_default_engine

        reset_default_engine()
        engine = get_default_engine()
        result = engine.evaluate("policy.github_actions.explicit_permissions", {"workflow": SEED_WORKFLOW})
        assert result.decision == Decision.DENY
        reset_default_engine()
