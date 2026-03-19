"""Graph definition and run entry point for the assurance runtime."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from pathlib import Path

from pydantic_graph import Graph
from taskos_contracts.models import TaskContract

from taskos_runtime.phases.approval import ApprovalNode
from taskos_runtime.phases.evidence_pack import EvidencePackNode
from taskos_runtime.phases.execute import ExecuteNode
from taskos_runtime.phases.failed import FailedNode
from taskos_runtime.phases.policy_check import PolicyCheckNode
from taskos_runtime.phases.recourse import RecourseNode
from taskos_runtime.phases.validate import ValidateNode
from taskos_runtime.state import FinalOutcome, RuntimeState


def build_graph() -> Graph[RuntimeState, None, FinalOutcome]:
    """Construct the phase-machine graph with all node types registered."""
    return Graph(
        nodes=[
            PolicyCheckNode,
            ApprovalNode,
            ExecuteNode,
            ValidateNode,
            RecourseNode,
            EvidencePackNode,
            FailedNode,
        ],
    )


def generate_run_id() -> str:
    """Generate a run ID as ISO 8601 timestamp + short random suffix."""
    ts = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    suffix = uuid.uuid4().hex[:6]
    return f"{ts}_{suffix}"


async def run_contract(
    contract: TaskContract,
    run_id: str | None = None,
    *,
    auto_approve: bool = True,
    checkpoint_dir: Path | None = None,
) -> FinalOutcome:
    """Run the full assurance pipeline for a given contract.

    Returns the final outcome with status, reason, and evidence directory.
    """
    if run_id is None:
        run_id = generate_run_id()

    if checkpoint_dir is None:
        checkpoint_dir = Path(f".taskos/runs/{run_id}")

    state = RuntimeState(
        contract=contract,
        run_id=run_id,
        checkpoint_dir=checkpoint_dir,
    )

    graph = build_graph()
    result = await graph.run(
        PolicyCheckNode(),
        state=state,
    )

    return result.output
