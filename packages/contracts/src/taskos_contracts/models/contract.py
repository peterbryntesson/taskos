"""TaskContract Pydantic model wrapping the task-contract JSON Schema."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class Intent(BaseModel):
    model_config = ConfigDict(strict=True)

    objective: str
    definition_of_done: str


class TaskCharacteristics(BaseModel):
    model_config = ConfigDict(strict=True)

    criticality: str
    uncertainty: str
    verifiability: str
    reversibility: str
    contextuality: str
    subjectivity: str


class Inputs(BaseModel):
    model_config = ConfigDict(strict=True)

    task_brief: str
    artifacts: list[str] | None = None
    assumptions: list[str] | None = None


class Outputs(BaseModel):
    model_config = ConfigDict(strict=True)

    deliverables: list[str]
    result_schema: dict[str, Any]


class Scope(BaseModel):
    model_config = ConfigDict(strict=True)

    in_bounds: list[str]
    out_of_bounds: list[str]
    write_targets: list[str]


class ToolPermission(BaseModel):
    model_config = ConfigDict(strict=True)

    name: str
    description: str | None = None
    input_schema: dict[str, Any] | None = None


class PermittedEdit(BaseModel):
    model_config = ConfigDict(strict=True)

    path: str
    allowed_operations: list[str]
    forbidden_literals: list[str] | None = None


class Permissions(BaseModel):
    model_config = ConfigDict(strict=True)

    tools: list[str | ToolPermission]
    network: bool
    side_effects: list[str]
    permitted_edits: list[PermittedEdit] | None = None


class DelegationPolicy(BaseModel):
    model_config = ConfigDict(strict=True)

    autonomy_mode: str
    subdelegation_allowed: bool
    authority_scope: str
    responsibility_scope: str


class TrustRequirements(BaseModel):
    model_config = ConfigDict(strict=True)

    minimum_trust_tier: str
    required_capability_credentials: list[str]


class MonitoringPolicy(BaseModel):
    model_config = ConfigDict(strict=True)

    target_level: str
    observability_mode: str
    transparency_level: str
    topology: str
    cadence: str


class ValidatorHook(BaseModel):
    model_config = ConfigDict(strict=True)

    id: str
    kind: str
    entrypoint: str
    target: str
    severity: str


class Validation(BaseModel):
    model_config = ConfigDict(strict=True)

    checks: list[str]
    fail_on: list[str]
    hooks: list[ValidatorHook]


class RecourseRule(BaseModel):
    model_config = ConfigDict(strict=True)

    id: str
    when: list[str]
    action: str
    max_attempts: int | None = None
    stop_if_same_finding_repeats: bool | None = None


class Recourse(BaseModel):
    model_config = ConfigDict(strict=True)

    on_validation_failure: str
    on_tool_denial: str
    on_ambiguity: str
    rules: list[RecourseRule] | None = None


class ApprovalCheckpoint(BaseModel):
    model_config = ConfigDict(strict=True)

    id: str
    trigger: str
    required: bool
    artifact: str
    on_approve: str
    on_reject: str


class Approvals(BaseModel):
    model_config = ConfigDict(strict=True)

    checkpoints: list[ApprovalCheckpoint]


class EvidenceReference(BaseModel):
    model_config = ConfigDict(strict=True)

    id: str
    kind: str
    path: str


class Evidence(BaseModel):
    model_config = ConfigDict(strict=True)

    requirements: list[str]
    references: list[EvidenceReference] | None = None


class Budget(BaseModel):
    model_config = ConfigDict(strict=True)

    max_runtime_seconds: int
    max_steps: int


class BackendTarget(BaseModel):
    model_config = ConfigDict(strict=True)

    backend: str
    mcp_server: str | None = None
    mcp_server_config: dict[str, Any] | None = None


class Execution(BaseModel):
    model_config = ConfigDict(strict=True)

    backend_targets: list[str | BackendTarget]
    topology: str | None = None


class Fixtures(BaseModel):
    model_config = ConfigDict(strict=True)

    fixture_root: str
    seed_repo_root: str
    expected_repo_root: str
    target_file: str
    working_copy_strategy: str


class Metadata(BaseModel):
    model_config = ConfigDict(strict=True)

    created_at: datetime
    owner: str | None = None
    tags: list[str] | None = None


class TaskContract(BaseModel):
    model_config = ConfigDict(strict=True)

    contract_version: str
    contract_id: str
    title: str
    intent: Intent
    task_characteristics: TaskCharacteristics
    inputs: Inputs
    outputs: Outputs
    scope: Scope
    permissions: Permissions
    delegation_policy: DelegationPolicy
    trust_requirements: TrustRequirements
    monitoring_policy: MonitoringPolicy
    validation: Validation
    recourse: Recourse
    approvals: Approvals
    evidence: Evidence
    budget: Budget
    execution: Execution
    fixtures: Fixtures
    metadata: Metadata
