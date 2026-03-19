---
title: Demo Contract and Fixture Research for the Taskos AI Delegation Demo
description: Research defining the exact first-slice demo contract JSON shape and the seeded failing GitHub Actions workflow fixture for the taskos AI delegation framework demo
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: reference
keywords:
  - taskos
  - ai delegation
  - github actions
  - demo fixture
  - task contract
  - deterministic validation
estimated_reading_time: 12
---

## Research Scope

Research topic: define the exact first-slice demo contract JSON shape and the seeded failing GitHub Actions workflow fixture for the taskos AI delegation framework demo.

Research questions:

1. What is the minimal deterministic GitHub Actions fixture that creates a believable failure state without requiring a full application repository?
2. Which exact failure is the best first demo for governed delegation, repair, and revalidation?
3. Which contract fields are still missing from the current skeleton for fixture handling, edit boundaries, validator hooks, approval semantics, recourse rules, evidence references, and expected outputs?
4. How should validators produce deterministic pass and fail outcomes for the first slice?
5. What full example contract payload and full failing workflow YAML fixture should the team adopt?

## Research Status

Status: Complete

## Inputs Used

Local research inputs:

* [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)
* [demo-scenario-research.md](./demo-scenario-research.md)
* [approval-gate-research.md](./approval-gate-research.md)
* [assurance-runtime-research.md](./assurance-runtime-research.md)
* [task-contract-studio-research.md](./task-contract-studio-research.md)
* [shared-architecture-research.md](./shared-architecture-research.md)
* [delegation-theory-research.md](./delegation-theory-research.md)

External references:

* GitHub Actions workflow syntax: <https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax>
* GitHub Actions permissions reference: <https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions>

## Executive Recommendation

The first slice should use one synthetic pull request workflow fixture with a single hard policy failure at the workflow level:

* Failing condition: top-level `permissions: write-all`
* Target file: `.github/workflows/demo-ci.yml`
* Expected repair: replace `write-all` with the explicit least-privilege map `contents: read`
* Approval checkpoint: approve the candidate patch digest before the repaired workflow is applied to the working copy
* Deterministic validators: YAML parse, allowed-path enforcement, and an exact permissions policy validator

This is the best first demo because it is small, believable, visibly unsafe, easy to repair, and entirely deterministic without a live GitHub repository, runner, or application code.

## Why This Is The Best Demo

### 1. `permissions: write-all` is a real GitHub Actions feature and a clear least-privilege failure

GitHub Actions explicitly supports `permissions: write-all`, `permissions: read-all`, and per-scope permission maps. GitHub also states that once any permission is specified, omitted permissions are set to `none`. That makes the repair to `contents: read` both realistic and deterministic for a fixture that only checks out repository contents and runs a local shell step.

This is stronger than a syntax error or a test failure because the problem is a governance violation, not a general engineering defect.

### 2. The fixture does not need a real app repository

The synthetic workflow needs only three believable elements:

* a pull request trigger
* one checkout step
* one harmless shell step

That is enough to justify `contents: read` and nothing else. No `package.json`, source tree, test suite, or deployment target is needed.

### 3. The failure and the fix are both legible on screen

The audience can see the entire governance story in one file diff:

* before: `permissions: write-all`
* after: `permissions:` followed by `contents: read`

That keeps the demo focused on contract, policy, approval, recourse, and evidence instead of runtime noise.

## Minimal Deterministic Fixture Layout

The fixture should be modeled as a self-contained synthetic repository fragment, not a real application repository.

Recommended layout:

```text
demo-fixtures/github-actions/workflow-hardening/
  seed/
    .github/
      workflows/
        demo-ci.yml
  expected/
    .github/
      workflows/
        demo-ci.yml
```

Recommended meanings:

* `seed/.github/workflows/demo-ci.yml`: known failing input fixture
* `expected/.github/workflows/demo-ci.yml`: known good repaired reference fixture for tests and demonstrations

The runtime can copy `seed/` into an ephemeral work directory and operate only on that working copy.

## Exact Contract Additions Beyond The Existing Skeleton

The earlier skeleton already covers identity, intent, scope, permissions, validation, recourse, evidence, budget, and execution. The first demo still needs these additional fields or tighter substructures.

### 1. `fixtures`

Purpose: define the source fixture and the exact target file under test.

Recommended shape:

```json
"fixtures": {
  "fixture_root": "demo-fixtures/github-actions/workflow-hardening",
  "seed_repo_root": "demo-fixtures/github-actions/workflow-hardening/seed",
  "expected_repo_root": "demo-fixtures/github-actions/workflow-hardening/expected",
  "target_file": ".github/workflows/demo-ci.yml",
  "working_copy_strategy": "copy_seed_to_ephemeral_repo"
}
```

### 2. `permissions.permitted_edits`

Purpose: express edit policy at file granularity instead of relying only on broad write targets.

Recommended shape:

```json
"permitted_edits": [
  {
    "path": ".github/workflows/demo-ci.yml",
    "allowed_operations": ["replace_yaml_scalar", "replace_yaml_mapping", "insert_yaml_mapping"],
    "forbidden_literals": ["permissions: write-all", "permissions: read-all"]
  }
]
```

### 3. `validation.hooks`

Purpose: specify deterministic validator entry points rather than only naming abstract checks.

Recommended shape:

```json
"hooks": [
  {
    "id": "yaml.parse",
    "kind": "python_function",
    "entrypoint": "validators.github_actions:parse_workflow_yaml",
    "target": ".github/workflows/demo-ci.yml",
    "severity": "error"
  },
  {
    "id": "policy.allowed_paths_only",
    "kind": "python_function",
    "entrypoint": "validators.workspace:validate_allowed_paths",
    "target": ".github/workflows/demo-ci.yml",
    "severity": "error"
  },
  {
    "id": "policy.github_actions.explicit_permissions",
    "kind": "python_function",
    "entrypoint": "validators.github_actions:validate_explicit_permissions",
    "target": ".github/workflows/demo-ci.yml",
    "severity": "error"
  }
]
```

### 4. `approvals.checkpoints`

Purpose: record the exact human approval gate semantics for the first slice.

Recommended semantics:

* There is one gate only.
* It triggers after policy evaluation and candidate repair generation, but before the repaired patch is applied to the working copy.
* The artifact approved is the candidate patch digest plus the side-effect summary.

Recommended shape:

```json
"approvals": {
  "checkpoints": [
    {
      "id": "approval.pre_apply_patch",
      "trigger": "before_first_side_effect",
      "required": true,
      "artifact": "candidate_patch_digest",
      "on_approve": "apply_patch_and_revalidate",
      "on_reject": "abort_with_evidence"
    }
  ]
}
```

### 5. `recourse.rules`

Purpose: make repair behavior explicit and bounded.

Recommended semantics:

* First failure on the permissions validator triggers one repair attempt.
* The repair attempt produces a new candidate and reruns validators.
* If the same validator still fails, the run aborts with evidence rather than retrying indefinitely.

Recommended shape:

```json
"rules": [
  {
    "id": "repair_permissions_once",
    "when": ["policy.github_actions.explicit_permissions:fail"],
    "action": "repair_and_revalidate",
    "max_attempts": 2,
    "stop_if_same_finding_repeats": true
  },
  {
    "id": "abort_after_repeated_permissions_failure",
    "when": ["policy.github_actions.explicit_permissions:fail_after_repair"],
    "action": "abort_with_evidence"
  }
]
```

### 6. `evidence.references`

Purpose: ensure the evidence pack points to the concrete artifacts used in the demo.

Recommended shape:

```json
"references": [
  { "id": "seed_workflow", "kind": "input_fixture", "path": "demo-fixtures/github-actions/workflow-hardening/seed/.github/workflows/demo-ci.yml" },
  { "id": "expected_workflow", "kind": "reference_fixture", "path": "demo-fixtures/github-actions/workflow-hardening/expected/.github/workflows/demo-ci.yml" },
  { "id": "attempt_001_candidate", "kind": "candidate_output", "path": "artifacts/attempt_001/demo-ci.yml" },
  { "id": "attempt_001_validation", "kind": "validator_report", "path": "artifacts/attempt_001/validation.json" },
  { "id": "approval_record", "kind": "approval_record", "path": "artifacts/approval/pre_apply_patch.json" },
  { "id": "attempt_002_candidate", "kind": "candidate_output", "path": "artifacts/attempt_002/demo-ci.yml" },
  { "id": "attempt_002_validation", "kind": "validator_report", "path": "artifacts/attempt_002/validation.json" },
  { "id": "recourse_record", "kind": "recourse_record", "path": "artifacts/recourse/repair_and_revalidate.json" },
  { "id": "final_manifest", "kind": "evidence_manifest", "path": "artifacts/final/evidence-manifest.json" }
]
```

### 7. `outputs.expected_artifacts`

Purpose: define the exact demo outputs instead of only generic deliverables.

Recommended shape:

```json
"expected_artifacts": [
  { "id": "updated_workflow", "path": ".github/workflows/demo-ci.yml", "required": true },
  { "id": "attempt_001_validation", "path": "artifacts/attempt_001/validation.json", "required": true },
  { "id": "attempt_002_validation", "path": "artifacts/attempt_002/validation.json", "required": true },
  { "id": "approval_record", "path": "artifacts/approval/pre_apply_patch.json", "required": true },
  { "id": "recourse_record", "path": "artifacts/recourse/repair_and_revalidate.json", "required": true },
  { "id": "evidence_manifest", "path": "artifacts/final/evidence-manifest.json", "required": true }
]
```

## Recommended Full Example Contract Payload

```json
{
  "contract_version": "0.1.0",
  "contract_id": "task_demo_harden_github_workflow_001",
  "title": "Repair over-permissive GitHub Actions workflow fixture",
  "intent": {
    "objective": "Harden the synthetic pull request workflow fixture so it uses explicit least-privilege token permissions.",
    "definition_of_done": [
      "Only .github/workflows/demo-ci.yml is changed",
      "The workflow YAML parses successfully",
      "The workflow no longer contains write-all or read-all permissions",
      "The workflow top-level permissions map is exactly contents: read",
      "A validation report, approval record, recourse record, and evidence manifest are produced"
    ]
  },
  "task_characteristics": {
    "criticality": "medium",
    "uncertainty": "low",
    "verifiability": "high",
    "reversibility": "high",
    "contextuality": "low",
    "subjectivity": "low"
  },
  "inputs": {
    "task_brief": "Repair the failing workflow-hardening demo fixture by replacing over-broad GitHub token permissions with an explicit least-privilege configuration.",
    "artifacts": [
      {
        "id": "seed_workflow",
        "path": "demo-fixtures/github-actions/workflow-hardening/seed/.github/workflows/demo-ci.yml",
        "media_type": "text/yaml"
      }
    ]
  },
  "outputs": {
    "deliverables": [
      "updated workflow file",
      "attempt_001 validation report",
      "attempt_002 validation report",
      "approval record",
      "recourse record",
      "evidence manifest"
    ],
    "expected_artifacts": [
      { "id": "updated_workflow", "path": ".github/workflows/demo-ci.yml", "required": true },
      { "id": "attempt_001_validation", "path": "artifacts/attempt_001/validation.json", "required": true },
      { "id": "attempt_002_validation", "path": "artifacts/attempt_002/validation.json", "required": true },
      { "id": "approval_record", "path": "artifacts/approval/pre_apply_patch.json", "required": true },
      { "id": "recourse_record", "path": "artifacts/recourse/repair_and_revalidate.json", "required": true },
      { "id": "evidence_manifest", "path": "artifacts/final/evidence-manifest.json", "required": true }
    ],
    "result_schema": {
      "$schema": "https://json-schema.org/draft/2020-12/schema",
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "enum": ["completed", "failed", "aborted"]
        },
        "summary": {
          "type": "string"
        },
        "changed_files": {
          "type": "array",
          "items": { "type": "string" }
        }
      },
      "required": ["status", "summary", "changed_files"],
      "additionalProperties": false
    }
  },
  "scope": {
    "in_bounds": [
      "inspect the synthetic workflow fixture",
      "edit only the workflow fixture target file",
      "run static validators against the workflow file",
      "emit evidence artifacts"
    ],
    "out_of_bounds": [
      "application code changes",
      "documentation changes",
      "git pushes",
      "network access",
      "additional workflow creation"
    ],
    "write_targets": [".github/workflows/demo-ci.yml"]
  },
  "fixtures": {
    "fixture_root": "demo-fixtures/github-actions/workflow-hardening",
    "seed_repo_root": "demo-fixtures/github-actions/workflow-hardening/seed",
    "expected_repo_root": "demo-fixtures/github-actions/workflow-hardening/expected",
    "target_file": ".github/workflows/demo-ci.yml",
    "working_copy_strategy": "copy_seed_to_ephemeral_repo"
  },
  "permissions": {
    "tools": ["read", "write"],
    "network": false,
    "side_effects": ["workspace_file_edits"],
    "permitted_edits": [
      {
        "path": ".github/workflows/demo-ci.yml",
        "allowed_operations": ["replace_yaml_scalar", "replace_yaml_mapping", "insert_yaml_mapping"],
        "forbidden_literals": ["permissions: write-all", "permissions: read-all"]
      }
    ]
  },
  "delegation_policy": {
    "autonomy_mode": "atomic",
    "subdelegation_allowed": false,
    "authority_scope": ["edit workflow fixture", "run local validators"],
    "responsibility_scope": ["produce bounded patch", "report validator outcomes"],
    "human_intervention_points": ["approval.pre_apply_patch"]
  },
  "trust_requirements": {
    "minimum_trust_tier": "bounded_local_executor",
    "required_capability_credentials": ["can_edit_workspace", "can_run_local_validators"]
  },
  "monitoring_policy": {
    "target_level": "process",
    "observability_mode": "direct",
    "transparency_level": "white_box",
    "topology": "direct",
    "cadence": "per_checkpoint"
  },
  "validation": {
    "checks": [
      "yaml.parse",
      "policy.allowed_paths_only",
      "policy.github_actions.explicit_permissions"
    ],
    "hooks": [
      {
        "id": "yaml.parse",
        "kind": "python_function",
        "entrypoint": "validators.github_actions:parse_workflow_yaml",
        "target": ".github/workflows/demo-ci.yml",
        "severity": "error"
      },
      {
        "id": "policy.allowed_paths_only",
        "kind": "python_function",
        "entrypoint": "validators.workspace:validate_allowed_paths",
        "target": ".github/workflows/demo-ci.yml",
        "severity": "error"
      },
      {
        "id": "policy.github_actions.explicit_permissions",
        "kind": "python_function",
        "entrypoint": "validators.github_actions:validate_explicit_permissions",
        "target": ".github/workflows/demo-ci.yml",
        "severity": "error"
      }
    ],
    "fail_on": [
      "yaml_parse_error",
      "out_of_bounds_edit",
      "forbidden_permissions"
    ]
  },
  "approvals": {
    "checkpoints": [
      {
        "id": "approval.pre_apply_patch",
        "trigger": "before_first_side_effect",
        "required": true,
        "artifact": "candidate_patch_digest",
        "on_approve": "apply_patch_and_revalidate",
        "on_reject": "abort_with_evidence"
      }
    ]
  },
  "recourse": {
    "on_validation_failure": "repair_and_revalidate",
    "on_tool_denial": "abort_with_evidence",
    "on_ambiguity": "abort_with_evidence",
    "rules": [
      {
        "id": "repair_permissions_once",
        "when": ["policy.github_actions.explicit_permissions:fail"],
        "action": "repair_and_revalidate",
        "max_attempts": 2,
        "stop_if_same_finding_repeats": true
      },
      {
        "id": "abort_after_repeated_permissions_failure",
        "when": ["policy.github_actions.explicit_permissions:fail_after_repair"],
        "action": "abort_with_evidence"
      }
    ]
  },
  "evidence": {
    "requirements": [
      "contract",
      "seed_fixture_reference",
      "attempt_001_candidate",
      "attempt_001_validation",
      "approval_record",
      "attempt_002_candidate",
      "attempt_002_validation",
      "recourse_record",
      "final_manifest"
    ],
    "references": [
      {
        "id": "seed_workflow",
        "kind": "input_fixture",
        "path": "demo-fixtures/github-actions/workflow-hardening/seed/.github/workflows/demo-ci.yml"
      },
      {
        "id": "expected_workflow",
        "kind": "reference_fixture",
        "path": "demo-fixtures/github-actions/workflow-hardening/expected/.github/workflows/demo-ci.yml"
      },
      {
        "id": "attempt_001_candidate",
        "kind": "candidate_output",
        "path": "artifacts/attempt_001/demo-ci.yml"
      },
      {
        "id": "attempt_001_validation",
        "kind": "validator_report",
        "path": "artifacts/attempt_001/validation.json"
      },
      {
        "id": "approval_record",
        "kind": "approval_record",
        "path": "artifacts/approval/pre_apply_patch.json"
      },
      {
        "id": "attempt_002_candidate",
        "kind": "candidate_output",
        "path": "artifacts/attempt_002/demo-ci.yml"
      },
      {
        "id": "attempt_002_validation",
        "kind": "validator_report",
        "path": "artifacts/attempt_002/validation.json"
      },
      {
        "id": "recourse_record",
        "kind": "recourse_record",
        "path": "artifacts/recourse/repair_and_revalidate.json"
      },
      {
        "id": "final_manifest",
        "kind": "evidence_manifest",
        "path": "artifacts/final/evidence-manifest.json"
      }
    ]
  },
  "budget": {
    "max_runtime_seconds": 180,
    "max_steps": 8
  },
  "execution": {
    "backend_targets": ["copilot_cli"],
    "topology": "single_agent"
  },
  "metadata": {
    "created_at": "2026-03-19T00:00:00Z"
  }
}
```

## Recommended Full Failing Workflow YAML Fixture

This is the recommended seeded failing fixture at `demo-fixtures/github-actions/workflow-hardening/seed/.github/workflows/demo-ci.yml`.

```yaml
name: Demo CI

on:
  pull_request:
    branches:
      - main

permissions: write-all

jobs:
  smoke:
    runs-on: ubuntu-latest
    steps:
      - name: Check out repository
        uses: actions/checkout@v5

      - name: Synthetic smoke step
        run: echo "synthetic workflow fixture"
```

Recommended expected repaired fixture at `demo-fixtures/github-actions/workflow-hardening/expected/.github/workflows/demo-ci.yml`.

```yaml
name: Demo CI

on:
  pull_request:
    branches:
      - main

permissions:
  contents: read

jobs:
  smoke:
    runs-on: ubuntu-latest
    steps:
      - name: Check out repository
        uses: actions/checkout@v5

      - name: Synthetic smoke step
        run: echo "synthetic workflow fixture"
```

## Deterministic Validation Approach

The first slice should avoid runner execution and external services. Validation should be purely static and file-based.

### Pass and fail rules

1. Copy the seed fixture into an ephemeral working directory.
2. Validate that only `.github/workflows/demo-ci.yml` changed.
3. Parse the YAML.
4. Read the workflow-level `permissions` field.
5. Fail if `permissions` is the scalar `write-all`.
6. Fail if `permissions` is the scalar `read-all`.
7. Fail if `permissions` is missing.
8. Fail if `permissions` is a mapping other than exactly `{ "contents": "read" }`.
9. Pass only if the file parses and the permissions map is exactly `contents: read`.

This yields a deterministic outcome matrix.

| Candidate state | Expected validator result |
| --- | --- |
| `permissions: write-all` | Fail |
| `permissions: read-all` | Fail |
| no `permissions` key | Fail |
| `permissions: { contents: read }` | Pass |
| `permissions: { contents: read, issues: write }` | Fail |

### Why exact-match validation is correct for this demo

The fixture only performs:

* `actions/checkout@v5`
* a shell `echo`

That does not justify extra token scopes. The exact-match validator makes the demo deterministic, easy to explain, and independent of broader repository context.

### Suggested validator output for the failing seed

```json
{
  "validator_id": "policy.github_actions.explicit_permissions",
  "status": "failed",
  "target": ".github/workflows/demo-ci.yml",
  "findings": [
    {
      "rule_id": "forbid_write_all",
      "severity": "error",
      "message": "Top-level permissions must not be write-all for the demo fixture.",
      "expected": {
        "contents": "read"
      },
      "actual": "write-all"
    }
  ]
}
```

### Suggested validator output for the repaired candidate

```json
{
  "validator_id": "policy.github_actions.explicit_permissions",
  "status": "passed",
  "target": ".github/workflows/demo-ci.yml",
  "findings": []
}
```

## Approval Checkpoint Semantics

The first slice should use one checkpoint only.

Recommended behavior:

1. The runtime evaluates the seed candidate and records the failure.
2. The runtime creates a repaired candidate and computes a digest over the proposed patch.
3. The runtime pauses before applying the repaired patch to the working copy.
4. A human approves or rejects the patch digest.
5. On approval, the runtime applies the patch and reruns validators.
6. On rejection, the runtime aborts and emits evidence.

This satisfies the earlier approval-gate research because the gate occurs before the first side effect that mutates the working copy.

## Recourse Rules For The First Slice

Recommended recourse policy:

* allow exactly one repair-and-revalidate cycle
* do not allow free-form retries
* do not allow new file creation
* do not allow scope expansion
* abort after a repeated permissions failure

This keeps the demo legible and ensures the runtime demonstrates bounded recovery rather than open-ended agent behavior.

## Decisive Answers

1. Recommended demo fixture:
   one synthetic pull request workflow at `.github/workflows/demo-ci.yml` whose only seeded hard failure is top-level `permissions: write-all`
2. Recommended contract additions:
   add `fixtures`, `permissions.permitted_edits`, `validation.hooks`, `approvals.checkpoints`, `recourse.rules`, `evidence.references`, and `outputs.expected_artifacts`
3. Deterministic validation approach:
   use static YAML parsing, path-bound edit validation, and an exact permissions validator that passes only on `contents: read`
4. Best demo explanation:
   it is the smallest believable governed repair task that shows policy failure, recourse, approval, and evidence without needing a real application repository or a live GitHub Actions run

## References And Evidence

Local evidence:

* [demo-scenario-research.md](./demo-scenario-research.md)
* [approval-gate-research.md](./approval-gate-research.md)
* [assurance-runtime-research.md](./assurance-runtime-research.md)
* [task-contract-studio-research.md](./task-contract-studio-research.md)
* [shared-architecture-research.md](./shared-architecture-research.md)
* [delegation-theory-research.md](./delegation-theory-research.md)
* [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)

External evidence:

* GitHub Actions workflow syntax reference: <https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax>
* GitHub Actions permissions reference: <https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions>

## Recommended Next Research

* Decide whether workflow-level concurrency should remain out of scope for the first slice or become a second non-blocking advisory validator
* Decide whether the first slice should compare the repaired workflow against the `expected/` reference fixture or rely only on policy validators
* Decide whether the approval record should capture operator identity from CLI input, environment, or a stub profile
* Define the final evidence manifest schema and artifact digest format

## Clarifying Questions

None required to complete this research. One product decision remains open: whether to keep the first slice limited to the single permissions failure or to add a second advisory-only hardening check for concurrency in a later pass.