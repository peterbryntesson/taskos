"""PolicyCheckNode — evaluates delegation policy before any side effects."""

from dataclasses import dataclass
from pathlib import Path

from pydantic_graph import BaseNode, GraphRunContext
from taskos_contracts.models import Decision

from taskos_runtime.state import FinalOutcome, RuntimeState


@dataclass
class PolicyCheckNode(BaseNode[RuntimeState, None, FinalOutcome]):
    """Run registered policy rules against the contract inputs."""

    async def run(self, ctx: GraphRunContext[RuntimeState, None]) -> "ApprovalNode | FailedNode":
        from taskos_runtime.phases.approval import ApprovalNode

        ctx.state.current_phase = "policy_check"
        contract = ctx.state.contract

        from taskos_runtime.policy.engine import get_default_engine

        engine = get_default_engine()

        for hook in contract.validation.hooks:
            if hook.kind == "python_function" and hook.id.startswith("policy."):
                input_data = _build_policy_input(ctx.state)
                try:
                    result = engine.evaluate(hook.id, input_data)
                except ValueError:
                    continue
                ctx.state.policy_results.append(result)
                if result.decision == Decision.DENY:
                    for obl in result.obligations:
                        ctx.state.tighter_constraints.append(obl.description)

        return ApprovalNode()


def _build_policy_input(state: RuntimeState) -> dict:
    """Build the input_data dict for policy evaluation from the current state."""
    contract = state.contract
    seed_path = Path(contract.fixtures.seed_repo_root) / contract.fixtures.target_file
    if seed_path.exists():
        workflow_content = seed_path.read_text(encoding="utf-8")
    elif state.candidate_output and "workflow_content" in state.candidate_output:
        workflow_content = state.candidate_output["workflow_content"]
    else:
        workflow_content = ""

    return {
        "workflow": workflow_content,
        "contract": contract.model_dump(mode="json"),
    }


# Deferred imports for pydantic_graph forward-ref resolution
from taskos_runtime.phases.approval import ApprovalNode as ApprovalNode  # noqa: E402, F811
from taskos_runtime.phases.failed import FailedNode as FailedNode  # noqa: E402
