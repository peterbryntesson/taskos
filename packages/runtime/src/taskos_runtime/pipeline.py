"""End-to-end pipeline orchestrator — Studio → Runtime → Verifier."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict
from taskos_contracts.models import TaskContract
from taskos_studio import normalize, render
from taskos_verifier.cli import verify_pack
from taskos_verifier.report import VerificationReport

from taskos_runtime.controller import run_contract
from taskos_runtime.executor import SeededMockExecutor, reset_executor, set_executor
from taskos_runtime.policy.engine import reset_default_engine
from taskos_runtime.state import FinalOutcome


class PipelineResult(BaseModel):
    """Result of a full pipeline run."""

    model_config = ConfigDict(strict=True)

    outcome: FinalOutcome
    verification: VerificationReport | None = None
    instruction_pack: dict[str, Any] | None = None


def load_contract(contract_path: str | Path) -> TaskContract:
    """Load a TaskContract from a JSON file."""
    return TaskContract.model_validate_json(Path(contract_path).read_bytes())


async def run_pipeline(
    contract_path: str | Path,
    *,
    responses: list[dict[str, Any]],
    run_id: str | None = None,
    auto_approve: bool = True,
    checkpoint_dir: Path | None = None,
    backend: str = "structured_llm",
) -> PipelineResult:
    """Run the full Studio → Runtime → Verifier pipeline.

    Args:
        contract_path: Path to the contract JSON file.
        responses: List of seeded executor responses for the mock executor.
        run_id: Optional run identifier.
        auto_approve: Whether to auto-approve at the approval gate.
        checkpoint_dir: Optional directory for checkpoints and evidence.
        backend: Backend name for rendering instruction pack.

    Returns:
        PipelineResult with outcome, verification report, and instruction pack.
    """
    # 1. Load contract
    contract = load_contract(contract_path)

    # 2. Normalize via Studio
    contract = normalize(contract)

    # 3. Render instruction pack via Studio (informational — executor builds its own)
    instruction_pack = render(contract, backend)

    # 4. Set up seeded mock executor
    reset_executor()
    reset_default_engine()
    executor = SeededMockExecutor(responses=responses)
    set_executor(executor)

    try:
        # 5. Run the assurance runtime
        outcome = await run_contract(
            contract,
            run_id=run_id,
            auto_approve=auto_approve,
            checkpoint_dir=checkpoint_dir,
        )

        # 6. Verify evidence pack (if one was produced)
        verification = None
        if outcome.evidence_dir:
            evidence_path = Path(outcome.evidence_dir)
            if evidence_path.exists():
                verification = verify_pack(evidence_path)

        return PipelineResult(
            outcome=outcome,
            verification=verification,
            instruction_pack=instruction_pack,
        )
    finally:
        reset_executor()
        reset_default_engine()
