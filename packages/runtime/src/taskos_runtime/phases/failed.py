"""FailedNode — terminal failure state."""

from dataclasses import dataclass

from pydantic_graph import BaseNode, End, GraphRunContext

from taskos_runtime.state import FinalOutcome, RuntimeState


@dataclass
class FailedNode(BaseNode[RuntimeState, None, FinalOutcome]):
    """Terminal node for failed runs — captures failure reason and evidence."""

    reason: str = "Unknown failure"

    async def run(self, ctx: GraphRunContext[RuntimeState, None]) -> End[FinalOutcome]:
        ctx.state.current_phase = "failed"

        # Assemble partial evidence even on failure
        from taskos_runtime.evidence import assemble_evidence_pack

        try:
            evidence_dir = assemble_evidence_pack(ctx.state)
            evidence_path = str(evidence_dir)
        except Exception:
            evidence_path = None

        return End(
            FinalOutcome(
                status="failure",
                run_id=ctx.state.run_id,
                reason=self.reason,
                evidence_dir=evidence_path,
            )
        )
