"""EvidencePackNode — assembles the final evidence pack with digest-indexed manifest."""

from dataclasses import dataclass

from pydantic_graph import BaseNode, End, GraphRunContext

from taskos_runtime.state import FinalOutcome, RuntimeState


@dataclass
class EvidencePackNode(BaseNode[RuntimeState, None, FinalOutcome]):
    """Assemble evidence pack directory and generate manifest.json."""

    async def run(self, ctx: GraphRunContext[RuntimeState, None]) -> End[FinalOutcome]:
        ctx.state.current_phase = "evidence_pack"

        from taskos_runtime.evidence import assemble_evidence_pack

        evidence_dir = assemble_evidence_pack(ctx.state)

        return End(
            FinalOutcome(
                status="success",
                run_id=ctx.state.run_id,
                reason="All validators passed — evidence pack assembled",
                evidence_dir=str(evidence_dir),
            )
        )
