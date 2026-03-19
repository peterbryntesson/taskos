"""ExecuteNode — runs the executor to produce candidate output."""

from dataclasses import dataclass

from pydantic_graph import BaseNode, GraphRunContext

from taskos_runtime.state import FinalOutcome, RuntimeState


@dataclass
class ExecuteNode(BaseNode[RuntimeState, None, FinalOutcome]):
    """Execute the task using the configured executor and produce candidate output."""

    async def run(self, ctx: GraphRunContext[RuntimeState, None]) -> "ValidateNode":
        from taskos_runtime.phases.validate import ValidateNode

        ctx.state.current_phase = "execute"
        ctx.state.attempt_count += 1

        # Import the executor registry to get the current executor
        from taskos_runtime.executor import get_executor

        executor = get_executor()

        # Build a minimal instruction pack
        instruction_pack = _build_instruction_pack(ctx.state)

        # Execute
        result = await executor.execute(instruction_pack, ctx.state.contract)
        ctx.state.candidate_output = result

        return ValidateNode()


def _build_instruction_pack(state: RuntimeState) -> dict:
    """Build a simple instruction pack dict from contract and constraints."""
    contract = state.contract
    pack = {
        "objective": contract.intent.objective,
        "definition_of_done": contract.intent.definition_of_done,
        "target_file": contract.fixtures.target_file,
        "seed_repo_root": contract.fixtures.seed_repo_root,
        "write_targets": contract.scope.write_targets,
        "constraints": state.tighter_constraints,
        "attempt_number": state.attempt_count,
    }
    return pack


# Deferred imports for pydantic_graph forward-ref resolution
from taskos_runtime.phases.validate import ValidateNode as ValidateNode  # noqa: E402, F811
