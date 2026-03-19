"""Tests for task intake and contract drafting."""

from __future__ import annotations

import pytest
from taskos_contracts.models.contract import TaskContract
from taskos_studio.intake import intake
from taskos_studio.templates import list_task_types


class TestIntake:
    def test_intake_workflow_hardening_returns_task_contract(self) -> None:
        contract = intake("Fix CI workflow permissions", task_type="workflow-hardening")
        assert isinstance(contract, TaskContract)

    def test_intake_uses_provided_task_brief(self) -> None:
        brief = "Make the CI workflow use least-privilege permissions"
        contract = intake(brief, task_type="workflow-hardening")
        assert contract.inputs.task_brief == brief

    def test_intake_workflow_hardening_matches_fixture_structure(self, demo_contract: TaskContract) -> None:
        contract = intake(demo_contract.inputs.task_brief, task_type="workflow-hardening")
        # Same contract_id and title from template
        assert contract.contract_id == demo_contract.contract_id
        assert contract.title == demo_contract.title
        # Same scope boundaries
        assert contract.scope.in_bounds == demo_contract.scope.in_bounds
        assert contract.scope.out_of_bounds == demo_contract.scope.out_of_bounds
        # Same validation hooks
        assert len(contract.validation.hooks) == len(demo_contract.validation.hooks)

    def test_intake_without_task_type_raises(self) -> None:
        with pytest.raises(ValueError, match="task_type is required"):
            intake("Some task brief")

    def test_intake_unknown_task_type_raises(self) -> None:
        with pytest.raises(ValueError, match="Unknown task_type"):
            intake("Some task brief", task_type="nonexistent-type")

    def test_list_task_types_includes_workflow_hardening(self) -> None:
        types = list_task_types()
        assert "workflow-hardening" in types
