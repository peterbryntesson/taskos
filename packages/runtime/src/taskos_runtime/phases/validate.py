"""ValidateNode — runs registered validator hooks against candidate output."""

from dataclasses import dataclass

from pydantic_graph import BaseNode, GraphRunContext

from taskos_runtime.state import FinalOutcome, RuntimeState


@dataclass
class ValidateNode(BaseNode[RuntimeState, None, FinalOutcome]):
    """Run all validator hooks from the contract and triage results."""

    async def run(self, ctx: GraphRunContext[RuntimeState, None]) -> "RecourseNode | EvidencePackNode":
        from taskos_runtime.phases.evidence_pack import EvidencePackNode
        from taskos_runtime.phases.recourse import RecourseNode

        ctx.state.current_phase = "validate"

        from taskos_runtime.validators.runner import run_validators

        results = run_validators(ctx.state)
        ctx.state.validator_results.extend(results)

        # Check for error-severity failures
        has_errors = any(r.status == "fail" and any(f.severity == "error" for f in r.findings) for r in results)

        if has_errors:
            return RecourseNode()

        return EvidencePackNode()


# Deferred imports for pydantic_graph forward-ref resolution
from taskos_runtime.phases.evidence_pack import EvidencePackNode as EvidencePackNode  # noqa: E402, F811
from taskos_runtime.phases.recourse import RecourseNode as RecourseNode  # noqa: E402, F811
