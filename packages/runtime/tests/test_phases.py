"""Tests for phase transitions and the full graph pipeline."""

from __future__ import annotations

from pathlib import Path

import pytest
from conftest import DEMO_CONTRACT_PATH, EXPECTED_WORKFLOW, SEED_WORKFLOW
from taskos_contracts.models import TaskContract
from taskos_runtime.controller import build_graph, run_contract
from taskos_runtime.executor import SeededMockExecutor, reset_executor, set_executor
from taskos_runtime.policy.engine import reset_default_engine


@pytest.fixture
def demo_contract() -> TaskContract:
    raw_json = DEMO_CONTRACT_PATH.read_bytes()
    return TaskContract.model_validate_json(raw_json)


@pytest.fixture(autouse=True)
def _reset_singletons():
    """Reset global singletons before each test."""
    reset_default_engine()
    reset_executor()
    yield
    reset_default_engine()
    reset_executor()


class TestGraphStructure:
    def test_graph_builds_without_error(self) -> None:
        graph = build_graph()
        assert graph is not None

    def test_graph_has_all_node_types(self) -> None:
        graph = build_graph()
        node_types = graph.get_nodes()
        node_names = {n.__name__ for n in node_types}
        expected = {
            "PolicyCheckNode",
            "ApprovalNode",
            "ExecuteNode",
            "ValidateNode",
            "RecourseNode",
            "EvidencePackNode",
            "FailedNode",
        }
        assert expected == node_names

    def test_mermaid_code_generates(self) -> None:
        graph = build_graph()
        code = graph.mermaid_code()
        assert "PolicyCheckNode" in code
        assert "EvidencePackNode" in code


class TestFullPipeline:
    @pytest.mark.anyio
    async def test_success_pipeline_with_good_output(self, demo_contract: TaskContract, tmp_path: Path) -> None:
        """Good output on first attempt → success."""
        executor = SeededMockExecutor(
            responses=[
                {
                    "workflow_content": EXPECTED_WORKFLOW,
                    "repaired_file_path": ".github/workflows/demo-ci.yml",
                    "permissions_applied": {"contents": "read"},
                    "modified_files": [".github/workflows/demo-ci.yml"],
                }
            ]
        )
        set_executor(executor)

        outcome = await run_contract(
            demo_contract,
            run_id="test-success",
            auto_approve=True,
            checkpoint_dir=tmp_path,
        )

        assert outcome.status == "success"
        assert outcome.evidence_dir is not None
        evidence_dir = Path(outcome.evidence_dir)
        assert (evidence_dir / "manifest.json").exists()

    @pytest.mark.anyio
    async def test_recourse_pipeline_with_repair(self, demo_contract: TaskContract, tmp_path: Path) -> None:
        """Bad output on attempt 1, good output on attempt 2 → success after recourse."""
        executor = SeededMockExecutor(
            responses=[
                # Attempt 1: bad — write-all still present
                {
                    "workflow_content": SEED_WORKFLOW,
                    "repaired_file_path": ".github/workflows/demo-ci.yml",
                    "permissions_applied": {},
                    "modified_files": [".github/workflows/demo-ci.yml"],
                },
                # Attempt 2: good — explicit permissions
                {
                    "workflow_content": EXPECTED_WORKFLOW,
                    "repaired_file_path": ".github/workflows/demo-ci.yml",
                    "permissions_applied": {"contents": "read"},
                    "modified_files": [".github/workflows/demo-ci.yml"],
                },
            ]
        )
        set_executor(executor)

        outcome = await run_contract(
            demo_contract,
            run_id="test-recourse",
            auto_approve=True,
            checkpoint_dir=tmp_path,
        )

        assert outcome.status == "success"
        assert outcome.evidence_dir is not None
