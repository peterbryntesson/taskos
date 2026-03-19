"""Contract templates for known task types."""

from __future__ import annotations

from datetime import UTC, datetime

from taskos_contracts.models.contract import (
    ApprovalCheckpoint,
    Approvals,
    BackendTarget,
    Budget,
    DelegationPolicy,
    Evidence,
    EvidenceReference,
    Execution,
    Fixtures,
    Inputs,
    Intent,
    Metadata,
    MonitoringPolicy,
    Outputs,
    Permissions,
    PermittedEdit,
    Recourse,
    RecourseRule,
    Scope,
    TaskCharacteristics,
    TaskContract,
    ToolPermission,
    TrustRequirements,
    Validation,
    ValidatorHook,
)

TEMPLATE_REGISTRY: dict[str, type] = {}


def register_template(task_type: str):
    """Decorator to register a template function for a task type."""

    def wrapper(fn):
        TEMPLATE_REGISTRY[task_type] = fn
        return fn

    return wrapper


def list_task_types() -> list[str]:
    """Return all registered task type names."""
    return sorted(TEMPLATE_REGISTRY.keys())


@register_template("workflow-hardening")
def workflow_hardening_template(task_brief: str) -> TaskContract:
    """Return a TaskContract for GitHub Actions workflow hardening."""
    return TaskContract(
        contract_version="0.1.0",
        contract_id="demo_workflow_hardening_001",
        title="Harden GitHub Actions CI workflow permissions",
        intent=Intent(
            objective="Replace overly permissive 'permissions: write-all' with least-privilege 'contents: read' "
            "in the demo CI workflow.",
            definition_of_done="The workflow file uses explicit least-privilege permissions and passes all three "
            "validators: YAML parse, allowed paths, and explicit permissions.",
        ),
        task_characteristics=TaskCharacteristics(
            criticality="medium",
            uncertainty="low",
            verifiability="deterministic",
            reversibility="fully_reversible",
            contextuality="low",
            subjectivity="low",
        ),
        inputs=Inputs(
            task_brief=task_brief,
            artifacts=["demo-fixtures/github-actions/workflow-hardening/seed/.github/workflows/demo-ci.yml"],
            assumptions=["The workflow only needs contents:read permission for checkout and shell steps."],
        ),
        outputs=Outputs(
            deliverables=["Repaired .github/workflows/demo-ci.yml with explicit permissions"],
            result_schema={
                "type": "object",
                "required": ["repaired_file_path", "permissions_applied"],
                "properties": {
                    "repaired_file_path": {"type": "string"},
                    "permissions_applied": {
                        "type": "object",
                        "properties": {"contents": {"type": "string"}},
                    },
                },
            },
        ),
        scope=Scope(
            in_bounds=[".github/workflows"],
            out_of_bounds=["src/", "package.json", "deployment/"],
            write_targets=[".github/workflows/demo-ci.yml"],
        ),
        permissions=Permissions(
            tools=[
                "read_file",
                "write_file",
                ToolPermission(
                    name="shell",
                    description="Run shell commands for validation",
                    input_schema={
                        "type": "object",
                        "properties": {"command": {"type": "string"}},
                        "required": ["command"],
                    },
                ),
            ],
            network=False,
            side_effects=["workspace_file_edits"],
            permitted_edits=[
                PermittedEdit(
                    path=".github/workflows/demo-ci.yml",
                    allowed_operations=["replace_yaml_scalar", "replace_yaml_mapping", "insert_yaml_mapping"],
                    forbidden_literals=["permissions: write-all", "permissions: read-all"],
                ),
            ],
        ),
        delegation_policy=DelegationPolicy(
            autonomy_mode="supervised",
            subdelegation_allowed=False,
            authority_scope="Edit workflow permissions only within .github/workflows/demo-ci.yml",
            responsibility_scope="Delegator retains responsibility for reviewing and approving the final patch",
        ),
        trust_requirements=TrustRequirements(
            minimum_trust_tier="standard",
            required_capability_credentials=["yaml_editing", "github_actions_knowledge"],
        ),
        monitoring_policy=MonitoringPolicy(
            target_level="step-by-step",
            observability_mode="tracing",
            transparency_level="full",
            topology="single_agent",
            cadence="real-time",
        ),
        validation=Validation(
            checks=["yaml_parse", "allowed_paths", "explicit_permissions"],
            fail_on=["yaml_parse_error", "out_of_bounds_write", "write_all_detected"],
            hooks=[
                ValidatorHook(
                    id="yaml.parse",
                    kind="python_function",
                    entrypoint="validators.github_actions:parse_workflow_yaml",
                    target=".github/workflows/demo-ci.yml",
                    severity="error",
                ),
                ValidatorHook(
                    id="policy.allowed_paths_only",
                    kind="python_function",
                    entrypoint="validators.workspace:validate_allowed_paths",
                    target=".github/workflows/demo-ci.yml",
                    severity="error",
                ),
                ValidatorHook(
                    id="policy.github_actions.explicit_permissions",
                    kind="python_function",
                    entrypoint="validators.github_actions:validate_explicit_permissions",
                    target=".github/workflows/demo-ci.yml",
                    severity="error",
                ),
            ],
        ),
        recourse=Recourse(
            on_validation_failure="retry_same_backend",
            on_tool_denial="escalate_to_human",
            on_ambiguity="escalate_to_human",
            rules=[
                RecourseRule(
                    id="repair_permissions_once",
                    when=["policy.github_actions.explicit_permissions:fail"],
                    action="repair_and_revalidate",
                    max_attempts=2,
                    stop_if_same_finding_repeats=True,
                ),
                RecourseRule(
                    id="abort_after_repeated_permissions_failure",
                    when=["policy.github_actions.explicit_permissions:fail_after_repair"],
                    action="abort_with_evidence",
                ),
            ],
        ),
        approvals=Approvals(
            checkpoints=[
                ApprovalCheckpoint(
                    id="approval.pre_apply_patch",
                    trigger="before_first_side_effect",
                    required=True,
                    artifact="candidate_patch_digest",
                    on_approve="apply_patch_and_revalidate",
                    on_reject="abort_with_evidence",
                ),
            ],
        ),
        evidence=Evidence(
            requirements=[
                "contract_snapshot",
                "input_fixture_digest",
                "candidate_output_digest",
                "validator_reports",
                "approval_record",
                "trace_bundle",
            ],
            references=[
                EvidenceReference(
                    id="seed_workflow",
                    kind="input_fixture",
                    path="demo-fixtures/github-actions/workflow-hardening/seed/.github/workflows/demo-ci.yml",
                ),
                EvidenceReference(
                    id="expected_workflow",
                    kind="reference_fixture",
                    path="demo-fixtures/github-actions/workflow-hardening/expected/.github/workflows/demo-ci.yml",
                ),
            ],
        ),
        budget=Budget(max_runtime_seconds=120, max_steps=10),
        execution=Execution(
            backend_targets=[
                "structured_llm",
                BackendTarget(
                    backend="copilot_cli",
                    mcp_server="copilot-cli-mcp",
                    mcp_server_config={
                        "allow_tools": ["read_file", "write_file", "shell(git status)"],
                        "deny_tools": ["shell(git push)", "shell(rm)"],
                    },
                ),
            ],
            topology="single_agent",
        ),
        fixtures=Fixtures(
            fixture_root="demo-fixtures/github-actions/workflow-hardening",
            seed_repo_root="demo-fixtures/github-actions/workflow-hardening/seed",
            expected_repo_root="demo-fixtures/github-actions/workflow-hardening/expected",
            target_file=".github/workflows/demo-ci.yml",
            working_copy_strategy="copy_seed_to_ephemeral_repo",
        ),
        metadata=Metadata(
            created_at=datetime(2026, 3, 19, tzinfo=UTC),
            owner="taskos-demo",
            tags=["demo", "github-actions", "workflow-hardening", "least-privilege"],
        ),
    )
