"""Tests for Pydantic v2 model wrappers."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from taskos_contracts.models import (
    ApprovalRecord,
    BackendTarget,
    Decision,
    EvidenceArtifact,
    EvidenceManifest,
    Finding,
    Obligation,
    PolicyEngine,
    PolicyResult,
    RecourseEvent,
    RuntimeRequest,
    TaskContract,
    ToolPermission,
    ValidatorResult,
)


class TestPolicyModels:
    def test_decision_enum_values(self) -> None:
        assert Decision.ALLOW == "allow"
        assert Decision.DENY == "deny"

    def test_obligation_round_trip(self) -> None:
        ob = Obligation(action="replace_permissions", description="Fix write-all", target=".permissions")
        data = ob.model_dump()
        restored = Obligation.model_validate(data)
        assert restored == ob

    def test_policy_result_round_trip(self) -> None:
        result = PolicyResult(
            decision=Decision.DENY,
            violations=["Top-level permissions: write-all detected"],
            obligations=[Obligation(action="replace_permissions", description="Fix write-all", target=".permissions")],
            policy_id="github-actions-least-privilege-v1",
            policy_version="1.0.0",
        )
        data = result.model_dump()
        restored = PolicyResult.model_validate(data)
        assert restored.decision == Decision.DENY
        assert len(restored.obligations) == 1

    def test_policy_engine_protocol_implementable(self) -> None:
        class DemoPolicyEngine:
            def evaluate(self, policy_id: str, input_data: dict[str, Any]) -> PolicyResult:
                return PolicyResult(
                    decision=Decision.ALLOW,
                    violations=[],
                    obligations=[],
                    policy_id=policy_id,
                    policy_version="1.0.0",
                )

        engine: PolicyEngine = DemoPolicyEngine()
        result = engine.evaluate("test-policy", {})
        assert result.decision == Decision.ALLOW


class TestToolPermission:
    def test_tool_permission_minimal(self) -> None:
        tp = ToolPermission(name="read_file")
        assert tp.name == "read_file"
        assert tp.description is None
        assert tp.input_schema is None

    def test_tool_permission_full(self) -> None:
        tp = ToolPermission(
            name="shell",
            description="Run shell commands",
            input_schema={"type": "object", "properties": {"command": {"type": "string"}}},
        )
        data = tp.model_dump()
        restored = ToolPermission.model_validate(data)
        assert restored.name == "shell"
        assert restored.input_schema is not None


class TestBackendTarget:
    def test_backend_target_minimal(self) -> None:
        bt = BackendTarget(backend="structured_llm")
        assert bt.mcp_server is None

    def test_backend_target_with_mcp(self) -> None:
        bt = BackendTarget(backend="copilot_cli", mcp_server="copilot-cli-mcp", mcp_server_config={"key": "value"})
        data = bt.model_dump()
        restored = BackendTarget.model_validate(data)
        assert restored.mcp_server == "copilot-cli-mcp"


class TestValidatorResult:
    def test_round_trip(self) -> None:
        vr = ValidatorResult(
            validator_id="yaml.parse",
            validator_type="schema",
            status="pass",
            findings=[],
            target=".github/workflows/demo-ci.yml",
        )
        data = vr.model_dump()
        restored = ValidatorResult.model_validate(data)
        assert restored.status == "pass"

    def test_with_findings(self) -> None:
        vr = ValidatorResult(
            validator_id="policy.explicit_permissions",
            validator_type="policy",
            status="fail",
            findings=[
                Finding(severity="error", message="write-all detected", path=".permissions", rule_id="no-write-all")
            ],
        )
        assert len(vr.findings) == 1
        assert vr.findings[0].rule_id == "no-write-all"


class TestEvidenceManifest:
    def test_round_trip(self) -> None:
        em = EvidenceManifest(
            manifest_id="manifest-001",
            manifest_version="0.1.0",
            contract_version="0.1.0",
            renderer_version="0.1.0",
            runtime_version="0.1.0",
            validator_versions={"yaml.parse": "1.0.0", "explicit_permissions": "1.0.0"},
            policy_bundle_version="1.0.0",
            contract_ref={"contract_id": "demo_001", "contract_version": "0.1.0"},
            request_ref={"request_id": "req-001"},
            artifacts=[
                EvidenceArtifact(id="seed", kind="input_fixture", path="seed/demo-ci.yml", digest="sha256:abc123")
            ],
            outcome="success",
            created_at=datetime(2026, 3, 19, tzinfo=UTC),
        )
        data = em.model_dump()
        restored = EvidenceManifest.model_validate(data)
        assert restored.manifest_id == "manifest-001"
        assert len(restored.validator_versions) == 2
        assert restored.policy_bundle_version == "1.0.0"


class TestRecourseEvent:
    def test_round_trip(self) -> None:
        re = RecourseEvent(
            event_id="recourse-001",
            trigger="policy.github_actions.explicit_permissions:fail",
            action_taken="repair_and_revalidate",
            attempt_number=1,
            outcome="resolved",
            timestamp=datetime(2026, 3, 19, tzinfo=UTC),
        )
        data = re.model_dump()
        restored = RecourseEvent.model_validate(data)
        assert restored.outcome == "resolved"


class TestApprovalRecord:
    def test_round_trip(self) -> None:
        ar = ApprovalRecord(
            id="approval-001",
            approver="human@example.com",
            approved_artifact_type="candidate_patch_digest",
            approved_artifact_path="artifacts/attempt_001/demo-ci.yml",
            approved_digest="sha256:def456",
            decision="approved",
            rationale="Permissions change looks correct",
            timestamp=datetime(2026, 3, 19, tzinfo=UTC),
        )
        data = ar.model_dump()
        restored = ApprovalRecord.model_validate(data)
        assert restored.decision == "approved"
        assert restored.approved_digest == "sha256:def456"


class TestRuntimeRequest:
    def test_round_trip(self) -> None:
        rr = RuntimeRequest(
            request_id="req-001",
            contract_ref={"contract_id": "demo_001", "contract_version": "0.1.0"},
            input_artifacts=[{"id": "seed_workflow", "path": "seed/.github/workflows/demo-ci.yml"}],
            requested_backend="structured_llm",
            risk_posture="conservative",
            operator="demo-operator",
            created_at=datetime(2026, 3, 19, tzinfo=UTC),
        )
        data = rr.model_dump()
        restored = RuntimeRequest.model_validate(data)
        assert restored.request_id == "req-001"


class TestTaskContract:
    def test_demo_contract_loads_as_model(self, demo_contract_path: Path) -> None:
        raw_json = demo_contract_path.read_text(encoding="utf-8")
        contract = TaskContract.model_validate_json(raw_json)
        assert contract.contract_id == "demo_workflow_hardening_001"
        assert contract.intent.objective.startswith("Replace")
        assert contract.fixtures.target_file == ".github/workflows/demo-ci.yml"

    def test_task_contract_json_schema_is_valid(self) -> None:
        schema = TaskContract.model_json_schema()
        assert "properties" in schema
        assert "contract_id" in schema["properties"]
