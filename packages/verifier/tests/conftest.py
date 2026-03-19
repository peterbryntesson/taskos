"""Shared fixtures for verifier tests."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest


def _sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


@pytest.fixture()
def good_pack(tmp_path: Path) -> Path:
    """Create a minimal valid evidence pack directory."""
    contract = {
        "contract_version": "1.0.0",
        "contract_id": "test-contract-001",
        "title": "Test Contract",
        "intent": {"objective": "Test", "definition_of_done": "Done"},
        "task_characteristics": {
            "criticality": "low",
            "uncertainty": "low",
            "verifiability": "deterministic",
            "reversibility": "fully_reversible",
            "contextuality": "low",
            "subjectivity": "low",
        },
        "inputs": {"task_brief": "Test brief", "artifacts": [], "assumptions": []},
        "outputs": {
            "deliverables": ["result.json"],
            "result_schema": {
                "type": "object",
                "properties": {"status": {"type": "string"}},
                "required": ["status"],
            },
        },
        "scope": {
            "in_bounds": ["src/"],
            "out_of_bounds": ["secrets/"],
            "write_targets": ["output/"],
        },
        "permissions": {"tools": [], "network": False, "side_effects": [], "permitted_edits": []},
        "delegation_policy": {
            "autonomy_mode": "supervised",
            "subdelegation_allowed": False,
            "authority_scope": "task",
            "responsibility_scope": "task",
        },
        "trust_requirements": {"minimum_trust_tier": "basic", "required_capability_credentials": []},
        "monitoring_policy": {
            "target_level": "standard",
            "observability_mode": "full",
            "transparency_level": "high",
            "topology": "single_agent",
            "cadence": "continuous",
        },
        "validation": {"checks": ["schema"], "fail_on": ["error"], "hooks": []},
        "recourse": {
            "on_validation_failure": "retry_same_backend",
            "on_tool_denial": "escalate_to_human",
            "on_ambiguity": "escalate_to_human",
            "rules": [],
        },
        "approvals": {"checkpoints": []},
        "evidence": {"requirements": ["manifest"], "references": []},
        "budget": {"max_runtime_seconds": 60, "max_steps": 10},
        "execution": {"backend_targets": ["local"], "topology": "single_agent"},
        "fixtures": {
            "fixture_root": "fixtures/",
            "seed_repo_root": "seed/",
            "expected_repo_root": "expected/",
            "target_file": "target.py",
            "working_copy_strategy": "copy",
        },
        "metadata": {"created_at": datetime.now(UTC).isoformat(), "owner": "test", "tags": []},
    }

    output = {"status": "success"}

    policy_decision = {
        "decision_id": "pd-001",
        "phase": "post_execution",
        "decision": "allow",
        "violations": [],
        "obligations": [],
        "policy_id": "policy-001",
        "policy_version": "1.0.0",
    }

    validator_result = {
        "validator_id": "v-001",
        "validator_type": "schema",
        "status": "pass",
        "findings": [],
        "target": "result.json",
        "executed_at": datetime.now(UTC).isoformat(),
    }

    contract_bytes = json.dumps(contract, indent=2).encode()
    output_bytes = json.dumps(output, indent=2).encode()
    policy_bytes = json.dumps(policy_decision, indent=2).encode()
    validator_bytes = json.dumps(validator_result, indent=2).encode()

    (tmp_path / "contract.json").write_bytes(contract_bytes)
    output_dir = tmp_path / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "result.json").write_bytes(output_bytes)
    (tmp_path / "policy-decision.json").write_bytes(policy_bytes)
    (tmp_path / "validator-result.json").write_bytes(validator_bytes)

    manifest = {
        "manifest_id": "manifest-001",
        "manifest_version": "1.0.0",
        "contract_version": "1.0.0",
        "renderer_version": "1.0.0",
        "runtime_version": "1.0.0",
        "validator_versions": {"v-001": "1.0.0"},
        "policy_bundle_version": "1.0.0",
        "contract_ref": {"contract_id": "test-contract-001", "contract_version": "1.0.0"},
        "request_ref": {"request_id": "req-001"},
        "artifacts": [
            {"id": "contract", "kind": "contract", "path": "contract.json", "digest": _sha256(contract_bytes)},
            {
                "id": "output",
                "kind": "output",
                "path": "output/result.json",
                "digest": _sha256(output_bytes),
            },
            {
                "id": "policy",
                "kind": "policy-decision",
                "path": "policy-decision.json",
                "digest": _sha256(policy_bytes),
            },
            {
                "id": "validator",
                "kind": "validator-result",
                "path": "validator-result.json",
                "digest": _sha256(validator_bytes),
            },
        ],
        "outcome": "success",
        "created_at": datetime.now(UTC).isoformat(),
    }

    (tmp_path / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return tmp_path


@pytest.fixture()
def bad_manifest_pack(tmp_path: Path) -> Path:
    """Create an evidence pack with an invalid manifest (missing required fields)."""
    manifest = {"manifest_id": "bad-001"}  # Missing most required fields
    (tmp_path / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return tmp_path
