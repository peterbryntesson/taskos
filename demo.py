"""Demo runner — demonstrates the full taskos governed delegation flow."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

CONTRACT_PATH = "demo-fixtures/github-actions/workflow-hardening/contract.json"

SEED_WORKFLOW = """\
name: CI
on:
  pull_request:
    branches: [main]
permissions: write-all
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run checks
        run: echo "Running checks..."
"""

EXPECTED_WORKFLOW = """\
name: CI
on:
  pull_request:
    branches: [main]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run checks
        run: echo "Running checks..."
"""


def _header(title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


def _section(title: str) -> None:
    print(f"\n--- {title} ---")


async def main(auto_approve: bool = False) -> int:
    from taskos_runtime.pipeline import PipelineResult, run_pipeline

    _header("taskos — Governed Delegation Demo")
    print("Scenario : GitHub Actions Workflow Hardening")
    print("Goal     : Replace 'permissions: write-all' with least-privilege 'contents: read'")
    print(f"Contract : {CONTRACT_PATH}")

    responses = [
        {
            "workflow_content": SEED_WORKFLOW,
            "repaired_file_path": ".github/workflows/demo-ci.yml",
            "permissions_applied": {},
            "modified_files": [".github/workflows/demo-ci.yml"],
        },
        {
            "workflow_content": EXPECTED_WORKFLOW,
            "repaired_file_path": ".github/workflows/demo-ci.yml",
            "permissions_applied": {"contents": "read"},
            "modified_files": [".github/workflows/demo-ci.yml"],
        },
    ]

    checkpoint_dir = Path(".taskos/runs/demo")

    _section("Running Pipeline: Studio → Runtime → Verifier")
    print("  1. Loading and normalizing contract via Studio...")
    print("  2. Rendering instruction pack for structured_llm backend...")
    print("  3. Starting assurance runtime with seeded mock executor...")

    result: PipelineResult = await run_pipeline(
        contract_path=CONTRACT_PATH,
        responses=responses,
        run_id="demo-run",
        auto_approve=auto_approve,
        checkpoint_dir=checkpoint_dir,
        backend="structured_llm",
    )

    _header("Pipeline Result")
    print(f"  Status : {result.outcome.status}")
    print(f"  Reason : {result.outcome.reason}")
    print(f"  Run ID : {result.outcome.run_id}")

    if result.outcome.evidence_dir:
        evidence_dir = Path(result.outcome.evidence_dir)
        print(f"  Evidence: {evidence_dir}")

        # Narrate what happened by reading the evidence pack
        if evidence_dir.exists() and (evidence_dir / "manifest.json").exists():
            manifest = json.loads((evidence_dir / "manifest.json").read_text(encoding="utf-8"))

            _section("Policy Check")
            policy_artifacts = [a for a in manifest["artifacts"] if a["kind"] == "policy_decision"]
            if policy_artifacts:
                for pa in policy_artifacts:
                    policy_path = evidence_dir / pa["path"]
                    if policy_path.exists():
                        policy = json.loads(policy_path.read_text(encoding="utf-8"))
                        print(f"  Decision : {policy.get('decision', 'N/A')}")
                        violations = policy.get("violations", [])
                        if violations:
                            for v in violations:
                                desc = v.get("description", str(v)) if isinstance(v, dict) else str(v)
                                print(f"  Violation: {desc}")
                        obligations = policy.get("obligations", [])
                        if obligations:
                            for o in obligations:
                                desc = o.get("description", str(o)) if isinstance(o, dict) else str(o)
                                print(f"  Obligation: {desc}")
            else:
                print("  No policy decisions recorded (input passed policy)")

            _section("Approval Gate")
            approval_artifacts = [a for a in manifest["artifacts"] if a["kind"] == "approval_record"]
            for aa in approval_artifacts:
                approval_path = evidence_dir / aa["path"]
                if approval_path.exists():
                    approval = json.loads(approval_path.read_text(encoding="utf-8"))
                    print(f"  Approver  : {approval.get('approver', 'N/A')}")
                    print(f"  Decision  : {approval.get('decision', 'N/A')}")
                    print(f"  Rationale : {approval.get('rationale', 'N/A')}")

            _section("Validation & Recourse")
            validator_artifacts = [a for a in manifest["artifacts"] if a["kind"] == "validator_report"]
            print(f"  Validation rounds: {len(validator_artifacts)}")
            for i, va in enumerate(validator_artifacts):
                val_path = evidence_dir / va["path"]
                if val_path.exists():
                    val = json.loads(val_path.read_text(encoding="utf-8"))
                    status = val.get("status", "N/A")
                    print(f"  Round {i + 1}: {val.get('validator_id', 'unknown')} → {status}")

            recourse_artifacts = [a for a in manifest["artifacts"] if a["kind"] == "recourse_event"]
            if recourse_artifacts:
                print(f"\n  Recourse events: {len(recourse_artifacts)}")
                for ra in recourse_artifacts:
                    rec_path = evidence_dir / ra["path"]
                    if rec_path.exists():
                        rec = json.loads(rec_path.read_text(encoding="utf-8"))
                        action = rec.get("action_taken", "N/A")
                        attempt = rec.get("attempt_number", "?")
                        print(f"    Action: {action} (attempt {attempt})")

    if result.verification:
        _header("Independent Verification")
        print(f"  Overall: {result.verification.overall_status}")
        for check in result.verification.checks:
            marker = "PASS" if check.status == "pass" else ("SKIP" if check.status == "skipped" else "FAIL")
            print(f"    [{marker}] {check.check_id}")

    _header("Demo Complete")
    if result.outcome.status == "success" and result.verification and result.verification.overall_status == "pass":
        print("  The governed delegation flow completed successfully.")
        print("  Evidence pack produced and independently verified.")
        return 0
    else:
        print("  The pipeline did not complete successfully.")
        return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="taskos Governed Delegation Demo")
    parser.add_argument("--auto-approve", action="store_true", help="Skip interactive approval gate")
    args = parser.parse_args()
    sys.exit(asyncio.run(main(auto_approve=args.auto_approve)))
