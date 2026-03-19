"""RecourseNode — handles validation failures with configured strategies."""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from pydantic_graph import BaseNode, GraphRunContext
from taskos_contracts.models import RecourseEvent

from taskos_runtime.state import FinalOutcome, RuntimeState


@dataclass
class RecourseNode(BaseNode[RuntimeState, None, FinalOutcome]):
    """Select and execute a recourse strategy based on validation failures."""

    async def run(self, ctx: GraphRunContext[RuntimeState, None]) -> "ExecuteNode | FailedNode":
        from taskos_runtime.phases.execute import ExecuteNode
        from taskos_runtime.phases.failed import FailedNode

        ctx.state.current_phase = "recourse"

        contract = ctx.state.contract
        budget = contract.budget

        # Check budget: max_steps
        if ctx.state.attempt_count >= budget.max_steps:
            event = RecourseEvent(
                event_id=str(uuid.uuid4()),
                trigger="budget_exceeded",
                action_taken="abort",
                attempt_number=ctx.state.attempt_count,
                outcome="budget_exhausted",
                details=f"Attempt {ctx.state.attempt_count} >= max_steps {budget.max_steps}",
                timestamp=datetime.now(UTC),
            )
            ctx.state.recourse_events.append(event)
            return FailedNode(reason="Budget exhausted — max_steps reached")

        # Determine strategy from recourse rules
        strategy = _select_strategy(ctx.state)

        if strategy == "retry_with_tighter_constraints":
            # Gather obligations from latest validation failures
            latest_failures = [r for r in ctx.state.validator_results if r.status == "fail"]
            for result in latest_failures:
                for finding in result.findings:
                    if finding.severity == "error":
                        ctx.state.tighter_constraints.append(finding.message)

            event = RecourseEvent(
                event_id=str(uuid.uuid4()),
                trigger="validation_failure",
                action_taken="retry_with_tighter_constraints",
                attempt_number=ctx.state.attempt_count,
                outcome="retry_scheduled",
                details=f"Added {len(ctx.state.tighter_constraints)} constraints for retry",
                timestamp=datetime.now(UTC),
            )
            ctx.state.recourse_events.append(event)
            return ExecuteNode()

        elif strategy == "escalate_to_human":
            event = RecourseEvent(
                event_id=str(uuid.uuid4()),
                trigger="validation_failure",
                action_taken="escalate_to_human",
                attempt_number=ctx.state.attempt_count,
                outcome="escalated",
                details="Escalated to human operator",
                timestamp=datetime.now(UTC),
            )
            ctx.state.recourse_events.append(event)
            return FailedNode(reason="Escalated to human — intervention required")

        # Fallback: abort
        event = RecourseEvent(
            event_id=str(uuid.uuid4()),
            trigger="validation_failure",
            action_taken="abort",
            attempt_number=ctx.state.attempt_count,
            outcome="no_strategy_matched",
            details="No recourse strategy matched",
            timestamp=datetime.now(UTC),
        )
        ctx.state.recourse_events.append(event)
        return FailedNode(reason="No matching recourse strategy")


def _select_strategy(state: RuntimeState) -> str:
    """Select a recourse strategy based on contract rules and current state."""
    contract = state.contract

    if not contract.recourse.rules:
        return contract.recourse.on_validation_failure

    # Check each rule's 'when' conditions against latest validator failures
    latest_failures = [r for r in state.validator_results if r.status == "fail"]
    failure_ids = {r.validator_id for r in latest_failures}

    for rule in contract.recourse.rules:
        # Check if any 'when' condition matches
        for condition in rule.when:
            validator_id, _, expected_status = condition.rpartition(":")
            if expected_status == "fail" and validator_id in failure_ids:
                # Check max_attempts
                if rule.max_attempts and state.attempt_count >= rule.max_attempts:
                    continue
                if rule.action in ("repair_and_revalidate", "retry_with_tighter_constraints"):
                    return "retry_with_tighter_constraints"
                if rule.action in ("escalate_to_human", "abort_with_evidence"):
                    return "escalate_to_human"

    return "escalate_to_human"


# Deferred imports for pydantic_graph forward-ref resolution
from taskos_runtime.phases.execute import ExecuteNode as ExecuteNode  # noqa: E402, F811
from taskos_runtime.phases.failed import FailedNode as FailedNode  # noqa: E402, F811
