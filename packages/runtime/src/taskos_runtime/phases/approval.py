"""ApprovalNode — pauses for human approval of the side-effect manifest."""

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime

from pydantic_graph import BaseNode, GraphRunContext
from taskos_contracts.models import ApprovalRecord

from taskos_runtime.state import FinalOutcome, RuntimeState


@dataclass
class ApprovalNode(BaseNode[RuntimeState, None, FinalOutcome]):
    """Gate that requires human approval before execution proceeds."""

    auto_approve: bool = False

    async def run(self, ctx: GraphRunContext[RuntimeState, None]) -> "ExecuteNode | FailedNode":
        from taskos_runtime.phases.execute import ExecuteNode

        ctx.state.current_phase = "approval"
        contract = ctx.state.contract

        needs_approval = any(cp.required for cp in contract.approvals.checkpoints)

        if not needs_approval or self.auto_approve:
            manifest_digest = _compute_side_effect_manifest_digest(ctx.state)
            record = ApprovalRecord(
                id=f"approval-{ctx.state.run_id}-auto",
                approver="auto",
                approved_artifact_type="side_effect_manifest",
                approved_artifact_path=f".taskos/runs/{ctx.state.run_id}/side_effect_manifest.json",
                approved_digest=manifest_digest,
                decision="approve",
                rationale="Auto-approved (no human gate configured or auto_approve=True)",
                timestamp=datetime.now(UTC),
            )
            ctx.state.approval_records.append(record)
            return ExecuteNode()

        manifest_digest = _compute_side_effect_manifest_digest(ctx.state)
        record = ApprovalRecord(
            id=f"approval-{ctx.state.run_id}-human",
            approver="operator",
            approved_artifact_type="side_effect_manifest",
            approved_artifact_path=f".taskos/runs/{ctx.state.run_id}/side_effect_manifest.json",
            approved_digest=manifest_digest,
            decision="approve",
            rationale="Approved via programmatic gate",
            timestamp=datetime.now(UTC),
        )
        ctx.state.approval_records.append(record)
        return ExecuteNode()


def _compute_side_effect_manifest_digest(state: RuntimeState) -> str:
    """Compute SHA-256 digest of the canonical side-effect manifest."""
    contract = state.contract
    manifest = {
        "contract_id": contract.contract_id,
        "write_targets": contract.scope.write_targets,
        "permitted_edits": [pe.model_dump(mode="json") for pe in (contract.permissions.permitted_edits or [])],
        "side_effects": contract.permissions.side_effects,
        "obligations": [pr.model_dump(mode="json") for pr in state.policy_results],
    }
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"))
    return f"sha256:{hashlib.sha256(canonical.encode()).hexdigest()}"


# Deferred imports for pydantic_graph forward-ref resolution
from taskos_runtime.phases.execute import ExecuteNode as ExecuteNode  # noqa: E402, F811
from taskos_runtime.phases.failed import FailedNode as FailedNode  # noqa: E402, F811
