"""RuntimeState dataclass — mutable context carried through the phase graph."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from pydantic import BaseModel, ConfigDict
from taskos_contracts.models import (
    ApprovalRecord,
    EvidenceArtifact,
    PolicyResult,
    RecourseEvent,
    TaskContract,
    ValidatorResult,
)


class FinalOutcome(BaseModel):
    """Terminal result of a graph run — either success or failure with evidence."""

    model_config = ConfigDict(strict=True)

    status: str  # "success" | "failure" | "aborted"
    run_id: str
    reason: str
    evidence_dir: str | None = None


@dataclass
class RuntimeState:
    """Mutable state threaded through every graph node via GraphRunContext."""

    contract: TaskContract
    run_id: str
    current_phase: str = "init"
    attempt_count: int = 0
    policy_results: list[PolicyResult] = field(default_factory=list)
    approval_records: list[ApprovalRecord] = field(default_factory=list)
    validator_results: list[ValidatorResult] = field(default_factory=list)
    recourse_events: list[RecourseEvent] = field(default_factory=list)
    candidate_output: dict | None = None
    evidence_artifacts: list[EvidenceArtifact] = field(default_factory=list)
    checkpoint_dir: Path = field(default_factory=lambda: Path(".taskos/runs"))
    tighter_constraints: list[str] = field(default_factory=list)
