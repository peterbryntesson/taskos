<!-- markdownlint-disable-file -->
---
title: AI Delegation Framework Research
description: Research covering the Assurance, Evidence, and Recourse Runtime and Task Contract Studio workstreams for a governed AI delegation framework
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: overview
keywords:
  - ai delegation
  - task contracts
  - evidence packs
  - validation
  - recourse
estimated_reading_time: 12
---

## Task Research: AI Delegation Framework

This research covers the two paired hackathon projects:

* Assurance, Evidence, and Recourse Runtime
* Task Contract Studio

The selected recommendation is to split ownership by authoring versus governance and to join both projects through a versioned shared artifact package. Task Contract Studio turns a plain-English task into a canonical contract and backend-specific instruction packs. The Runtime decides whether the contract may run, captures evidence during execution, validates outcomes, applies recourse, and emits an evidence pack. DeepMind's Intelligent AI Delegation framing strengthens this recommendation by treating delegation as a risk-adaptive control problem with explicit authority transfer, monitoring, and accountable recovery rather than a planning trick alone.

The deeper research pass resolves the main first-slice decisions. The first implementation should be Python-first in a single workspace with a shared JSON Schema package, a lightweight Studio, a custom checkpointed Runtime controller, and an independent Verifier. The first demo should be a narrow workflow-hardening task against one synthetic GitHub Actions file with a seeded least-privilege policy failure, a repair-and-revalidate recourse path, and one policy-driven human approval interrupt before the first side effect. The first evidence pack should be digest-indexed and unsigned in slice one, while the Verifier independently checks schema, digests, referential integrity, and a narrow allowlist of deterministic replayable checks rather than attempting full runtime replay.

## Task Implementation Requests

* Define the collaboration boundary between Task Contract Studio and the Runtime
* Identify the shared schemas and interfaces both projects must align on from day one
* Select one end-to-end architecture that demonstrates governed delegation rather than prompt orchestration only
* Evaluate alternatives for contract format, runtime control, validation, evidence packaging, and human approval gates
* Produce a research handoff suitable for implementation planning in a greenfield repository

## Scope and Success Criteria

* Scope: Research only. No implementation outside `.copilot-tracking/research/`. Cover contract design, runtime control flow, validation, evidence, recourse, approval gates, and the project split.
* Assumptions:
  * The repository is effectively greenfield from an implementation standpoint
  * The first deliverable should be a narrow vertical slice rather than a full platform
  * The hackathon needs one credible path that works across at least two execution backends
  * Shared schemas matter more than user interface polish in the first slice
* Success Criteria:
  * A plain-English engineering task can be shown becoming a governed contract
  * Invalid or low-quality outputs are detected automatically
  * At least three recourse patterns are defined and placed in the control flow
  * Evidence can be packaged so an external reviewer can inspect the run without trusting the runtime UI
  * The split of work between the two hackathon projects is explicit and practical

## Outline

1. Confirm repository context and implementation constraints
2. Research the contract model for Task Contract Studio
3. Research the control model for the Runtime
4. Define the shared versioned interfaces between the two tracks
5. Resolve the first-slice stack, demo scenario, and approval placement
6. Capture the recommended implementation slice and next steps

## Potential Next Research

* Prototype a 2-3 phase spike using `pydantic_graph` + `PydanticAI Agent` to validate the hybrid architecture in practice
  * Reasoning: The hybrid runtime recommendation is evidence-backed but unverified in code. A minimal spike would confirm ergonomics and evidence capture alignment.
  * Reference: [orchestration-alternatives-2026-research.md](../subagents/2026-03-19/orchestration-alternatives-2026-research.md)
* Investigate regorus Python wheel building and CI automation for slice 2 policy engine
  * Reasoning: regorus is the recommended slice 2+ policy engine, but Python wheels must be built from source since they are not on PyPI
  * Reference: [policy-engine-alternatives-research.md](../subagents/2026-03-19/policy-engine-alternatives-research.md)
* Prototype MCP server wrapper for the structured_llm backend
  * Reasoning: MCP structural awareness is recommended for slice one, but the renderer-as-MCP-client pattern needs validation
  * Reference: [agent-protocol-interop-research.md](../subagents/2026-03-19/agent-protocol-interop-research.md)
* Evaluate `pydantic_graph` beta APIs (Steps, Joins, Parallel Execution) for future taskos phases
  * Reasoning: Beta APIs could simplify multi-check validation and parallel execution paths in future slices
  * Reference: [orchestration-alternatives-2026-research.md](../subagents/2026-03-19/orchestration-alternatives-2026-research.md)
* Define the exact verifier allowlist and evidence-pack folder convention
  * Reasoning: The verifier boundary is selected, but the CLI still needs pinned replayable checks and a stable pack layout
  * Reference: [evidence-verifier-boundary-research.md](../subagents/2026-03-19/evidence-verifier-boundary-research.md)

## Research Executed

### File Analysis

* The repository is effectively a research-only workspace with no existing implementation assets, package manifests, schemas, tests, or CLI entrypoints: [repo-context-research.md](../subagents/2026-03-19/repo-context-research.md#L31)
* The main repository-local artifact is this research brief and its related subagent notes, which means the implementation should be treated as greenfield: [repo-context-research.md](../subagents/2026-03-19/repo-context-research.md#L45)
* The recommended architecture therefore has to include schema ownership, package boundaries, and a minimal repository structure from the start: [repo-context-research.md](../subagents/2026-03-19/repo-context-research.md#L66)
* The deeper implementation pass selected a Python-first workspace with one shared JSON Schema package and separate Studio, Runtime, and Verifier packages rather than a TypeScript-first or mixed split: [implementation-stack-research.md](../subagents/2026-03-19/implementation-stack-research.md)
* The selected first demo is a narrow GitHub Actions workflow-hardening scenario against a single seeded fixture rather than a broad CI repair, documentation task, or pure schema-generation flow: [demo-scenario-research.md](../subagents/2026-03-19/demo-scenario-research.md)
* The selected first approval pattern is one policy-driven interrupt after pre-execution policy and before the first side effect, recorded directly in the evidence manifest: [approval-gate-research.md](../subagents/2026-03-19/approval-gate-research.md)
* The runtime control primitive is now resolved in favor of a minimal custom Python phase machine with persisted checkpoints, typed domain artifacts, and OpenTelemetry-backed journaling rather than LangGraph for the first slice: [runtime-controller-choice-research.md](../subagents/2026-03-19/runtime-controller-choice-research.md)
* The exact first demo fixture is now resolved to one synthetic pull request workflow with top-level `permissions: write-all`, repaired to an explicit `contents: read` map under a single-file edit boundary: [demo-contract-fixture-research.md](../subagents/2026-03-19/demo-contract-fixture-research.md)
* The evidence boundary is now resolved to an unsigned digest-indexed manifest plus an independent verifier that checks schema, digests, referential integrity, and deterministic replayable checks rather than structure-only validation or full replay: [evidence-verifier-boundary-research.md](../subagents/2026-03-19/evidence-verifier-boundary-research.md)

#### Refinement Pass Findings (2026-03-19)

* The policy engine decision is refined: Python-native policy evaluation with Pydantic models for slice 1, migrating to regorus (embedded Rego) for slice 2+. OPA server is eliminated as unnecessary operational overhead. Cedar and Oso are disqualified: [policy-engine-alternatives-research.md](../subagents/2026-03-19/policy-engine-alternatives-research.md)
* The runtime controller decision is refined: hybridize the custom phase machine with `pydantic_graph` (typed state machine from PydanticAI) as the backbone and `PydanticAI Agent` for LLM invocation steps. This preserves demo transparency while eliminating significant custom infrastructure: [orchestration-alternatives-2026-research.md](../subagents/2026-03-19/orchestration-alternatives-2026-research.md)
* MCP structural awareness should be added to the contract model for slice 1. Tool permissions should support MCP-compatible tool objects with `name` and `inputSchema`. A2A is deferred: [agent-protocol-interop-research.md](../subagents/2026-03-19/agent-protocol-interop-research.md)
* Checkpoint persistence is resolved: JSON files using write-then-rename atomicity, not SQLite. JSON checkpoints are direct evidence artifacts with zero translation cost: [persistence-testing-research.md](../subagents/2026-03-19/persistence-testing-research.md)
* Testing strategy is defined: four-tier pytest approach with unit tests, integration tests (seeded mock executor), snapshot tests (syrupy), and verifier fixture tests: [persistence-testing-research.md](../subagents/2026-03-19/persistence-testing-research.md)

### Code Search Results

* Workspace search for delegation, evidence, recourse, and validator terms only matched research markdown files, not code or schemas: [assurance-runtime-research.md](../subagents/2026-03-19/assurance-runtime-research.md#L24)
* No local researcher-subagent instructions were present in the workspace. Research used the hve-core fallback location as instructed: [repo-context-research.md](../subagents/2026-03-19/repo-context-research.md#L27)

### External Research

* JSON Schema draft 2020-12 is the strongest canonical format for the contract because it is standard, machine-validatable, language-agnostic, and compatible with structured-output workflows: [task-contract-studio-research.md](../subagents/2026-03-19/task-contract-studio-research.md#L31)
* OpenAI Structured Outputs imposes important renderer constraints, including root object schemas, required fields, and `additionalProperties: false`, which argues for a canonical contract that is rendered per backend rather than used raw: [task-contract-studio-research.md](../subagents/2026-03-19/task-contract-studio-research.md#L77)
* Copilot CLI maps well to the contract model because it supports programmatic prompting and explicit tool allow and deny controls: [task-contract-studio-research.md](../subagents/2026-03-19/task-contract-studio-research.md#L87)
* OPA is a strong policy engine because it can produce structured allow, deny, and obligation decisions rather than only a boolean result: [assurance-runtime-research.md](../subagents/2026-03-19/assurance-runtime-research.md#L41)
* OpenTelemetry traces are well-suited to step-level runtime evidence because they provide trace IDs, hierarchy, timestamps, and status rather than flat logs only: [assurance-runtime-research.md](../subagents/2026-03-19/assurance-runtime-research.md#L31)
* W3C PROV provides the most useful evidence vocabulary for the demo because it models entities, activities, agents, and bundles without forcing a graph-first implementation: [assurance-runtime-research.md](../subagents/2026-03-19/assurance-runtime-research.md#L46)
* DeepMind's Intelligent AI Delegation paper reinforces the selected architecture and adds missing governance vocabulary, especially task characteristics, trust-calibrated autonomy, adaptive coordination, privilege attenuation, and transitive accountability via attestation: [delegation-theory-research.md](../subagents/2026-03-19/delegation-theory-research.md#L31)
* LangGraph remains a credible future orchestration option because it supports interrupts, checkpointing, replay, and streaming, but its graph-native execution model and node re-execution semantics make it less transparent than a small custom controller for the first governed delegation slice: [runtime-controller-choice-research.md](../subagents/2026-03-19/runtime-controller-choice-research.md)
* GitHub Actions workflow permissions provide a strong deterministic demo because `permissions: write-all` is a real and visibly over-broad configuration that can be repaired to `contents: read` without needing a live runner or application code: [demo-contract-fixture-research.md](../subagents/2026-03-19/demo-contract-fixture-research.md)
* SLSA, DSSE, and in-toto patterns support a later signing upgrade path, but they also show that signatures are only meaningful when the demo carries a real trust-root story, which the first slice does not need: [evidence-verifier-boundary-research.md](../subagents/2026-03-19/evidence-verifier-boundary-research.md)

### Project Conventions

* Standards referenced: task-research prompt, markdown authoring instructions, writing style instructions
* Instructions followed: create and edit files only under `.copilot-tracking/research/`, use verified findings from tool usage, drive toward one recommended approach per scenario, and treat the current repository state as greenfield unless evidence says otherwise

## Key Discoveries

### Project Structure

The repository currently contains only research artifacts. There is no implementation baseline to preserve or extend. That creates two practical consequences:

* The hackathon should optimize for a narrow vertical slice that proves the architecture
* Shared schemas and interface ownership must be introduced explicitly, because nothing in the repository already encodes those decisions

This conclusion is supported by the repository context findings in [repo-context-research.md](../subagents/2026-03-19/repo-context-research.md#L31).

### Implementation Patterns

The combined research points to one stable pattern:

* Use a canonical JSON contract validated by JSON Schema
* Render that contract into executor-specific instruction packs rather than relying on prompt templates alone
* Execute under a checkpointed runtime control loop with policy checks, validators, evidence capture, and recourse
* Package the results as a digest-indexed evidence manifest that references contract, traces, validator outputs, approvals, and recourse history
* Implement the first slice in Python so the schema, typed models, validators, policy checks, and tracing stack stay in one ecosystem while the contract remains language-neutral
* Use `pydantic_graph` as the typed state machine backbone for the Runtime, with each phase as a `BaseNode` dataclass, and `PydanticAI Agent` for LLM invocation steps — preserving demo transparency while eliminating custom infrastructure for persistence, pause/resume, and visualization
* Use Python-native policy evaluation with Pydantic `PolicyResult` models for slice 1, behind a `PolicyEngine` protocol interface that can be swapped to regorus (embedded Rego) in slice 2+
* Persist checkpoints as JSON files under `.taskos/runs/{run_id}/` using write-then-rename atomicity — checkpoints are direct evidence artifacts with zero translation cost
* Demonstrate the architecture on one bounded workflow-hardening task that deliberately fails a least-privilege policy check on top-level `permissions: write-all` before repair and revalidation to `contents: read`
* Include one approval checkpoint before the first side effect so authority transfer and human control are visible in the evidence trail
* Extend `permissions.tools` to support MCP-compatible tool objects with `name` and optional `inputSchema` alongside string shorthand, to prevent painful migration when full MCP support is added
* Export an unsigned digest-indexed evidence pack and verify it offline through schema validation, digest recomputation, referential integrity checks, and a small deterministic replay allowlist rather than by re-running the agent
* Test with a four-tier pytest approach: unit tests for validators and policy, integration tests with seeded mock executor, snapshot tests for evidence manifests, and verifier fixture tests with known-good and known-bad packs

The division of work should be authoring versus governance, not frontend versus backend and not planning versus execution: [shared-architecture-research.md](../subagents/2026-03-19/shared-architecture-research.md#L23).

The delegation-theory review sharpens this pattern in three ways:

* Task design should include first-class task characteristics such as criticality, uncertainty, verifiability, reversibility, contextuality, and subjectivity before execution begins
* Permissions should be risk-adaptive rather than static only, which means the contract should express autonomy mode, subdelegation rules, and monitoring policy explicitly
* Evidence should be able to show authority transfer and accountability flow, not only final validation results, so later recursive delegation can remain inspectable

### Complete Examples

Canonical contract skeleton:

```json
{
  "contract_version": "0.1.0",
  "contract_id": "task_fix_ci_workflow_001",
  "title": "Fix failing CI workflow",
  "intent": {
    "objective": "Repair the repository CI workflow so pull requests run lint and unit tests successfully.",
    "definition_of_done": [
      "Workflow definition is updated in allowed paths",
      "Lint passes",
      "Unit tests pass",
      "Execution output includes validation results and evidence references"
    ]
  },
  "task_characteristics": {
    "criticality": "medium",
    "uncertainty": "low",
    "verifiability": "high",
    "reversibility": "high",
    "contextuality": "medium",
    "subjectivity": "low"
  },
  "inputs": {
    "task_brief": "Fix the CI workflow so PRs run lint and unit tests successfully."
  },
  "outputs": {
    "deliverables": ["updated workflow file", "validation report", "evidence manifest"],
    "result_schema": {
      "$schema": "https://json-schema.org/draft/2020-12/schema",
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "enum": ["completed", "failed", "escalation_required"]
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
    "in_bounds": ["inspect workflow files", "edit workflow files", "run lint", "run unit tests"],
    "out_of_bounds": ["application source changes", "deployment changes"],
    "write_targets": [".github/workflows/**"]
  },
  "permissions": {
    "tools": ["write", "shell(git status)", "shell(npm test)"],
    "network": false,
    "side_effects": ["workspace_file_edits"]
  },
  "delegation_policy": {
    "autonomy_mode": "atomic",
    "subdelegation_allowed": false,
    "authority_scope": ["edit workflow files", "run local validation"],
    "responsibility_scope": ["produce bounded patch", "report validation status"]
  },
  "trust_requirements": {
    "minimum_trust_tier": "bounded_local_executor",
    "required_capability_credentials": ["can_edit_workspace", "can_run_tests"]
  },
  "monitoring_policy": {
    "target_level": "process",
    "observability_mode": "direct",
    "transparency_level": "white_box",
    "topology": "direct",
    "cadence": "per_checkpoint"
  },
  "validation": {
    "checks": ["schema", "lint", "unit_tests"],
    "fail_on": ["schema_error", "test_failure"]
  },
  "recourse": {
    "on_validation_failure": "retry_with_tighter_constraints",
    "on_tool_denial": "escalate_to_human",
    "on_ambiguity": "escalate_to_human"
  },
  "evidence": {
    "requirements": ["contract", "trace", "validation_reports", "final_manifest"]
  },
  "budget": {
    "max_runtime_seconds": 300,
    "max_steps": 20
  },
  "execution": {
    "backend_targets": ["structured_llm", "copilot_cli"],
    "topology": "single_agent"
  },
  "metadata": {
    "created_at": "2026-03-19T00:00:00Z"
  }
}
```

Evidence manifest skeleton:

```json
{
  "manifest_version": "1.0",
  "task_id": "task_fix_ci_workflow_001",
  "attempt_id": "attempt_002",
  "status": "accepted",
  "contract": {
    "id": "task_fix_ci_workflow_001",
    "sha256": "...",
    "schema": "task-contract.schema.json"
  },
  "policy_checks": [
    {
      "stage": "pre_execution",
      "engine": "opa",
      "decision": "allow-with-obligations",
      "sha256": "..."
    }
  ],
  "trace": {
    "trace_id": "...",
    "artifact": "trace.json",
    "sha256": "..."
  },
  "validations": [
    {
      "validator": "schema",
      "result": "pass",
      "artifact": "validation-schema.json",
      "sha256": "..."
    }
  ],
  "recourse": [
    {
      "type": "repair",
      "trigger": "missing_required_field",
      "source_attempt": "attempt_001",
      "result_attempt": "attempt_002"
    }
  ],
  "approvals": [],
  "attestation_chain": [
    {
      "delegator": "runtime",
      "delegatee": "structured_llm",
      "authority_scope": ["draft_patch", "summarize_changes"],
      "liability_path": ["runtime"]
    }
  ],
  "provenance": {
    "activity_id": "attempt_002",
    "agents": ["runtime", "validator.schema", "validator.policy"]
  },
  "authority_transfer_record": {
    "grants": ["workspace_file_edits", "local_test_execution"],
    "revocations": []
  }
}
```

### API and Schema Documentation

Relevant external specifications and references:

* JSON Schema overview: <https://json-schema.org/overview/what-is-jsonschema>
* JSON Schema object modeling: <https://json-schema.org/understanding-json-schema/reference/object>
* OpenAI Structured Outputs: <https://developers.openai.com/api/docs/guides/structured-outputs>
* GitHub Copilot CLI concepts: <https://docs.github.com/en/copilot/concepts/agents/copilot-cli/about-copilot-cli>
* GitHub CLI `gh copilot` manual: <https://cli.github.com/manual/gh_copilot>
* Open Policy Agent docs: <https://www.openpolicyagent.org/docs/latest/>
* OpenTelemetry traces: <https://opentelemetry.io/docs/concepts/signals/traces/>
* W3C PROV overview: <https://www.w3.org/TR/prov-overview/>

### Configuration Examples

Backend rendering strategy for two initial targets:

```yaml
canonical_contract:
  format: json
  schema: json-schema-draft-2020-12
  storage: append-only documents

backend_renderers:
  - name: structured_llm
    output_mode: strict_json_schema
    notes:
      - root object only
      - required fields only
      - additionalProperties false
  - name: copilot_cli
    output_mode: prompt_plus_post_validation
    notes:
      - map allowed tools to allow flags
      - map denied tools to deny flags
      - validate response after execution

runtime:
  policy_engine_slice_1: python-native-pydantic
  policy_engine_slice_2: regorus-embedded-rego
  policy_interface: protocol-based-pluggable
  tracing: opentelemetry-via-pydantic-logfire
  evidence_model: prov-inspired manifest
  recourse_engine: explicit state machine
  delegation_controls:
    - task-characteristics-aware
    - trust-calibrated autonomy
    - checkpoint monitoring policy
    - authority transfer recording
  mcp_awareness: structural-tool-permission-alignment

first_slice_stack:
  language: python
  workspace: uv
  typed_models: pydantic-v2
  controller: pydantic-graph-hybrid-with-pydanticai-agent
  policy_engine: python-native-pydantic-with-protocol-interface
  verifier: independent-cli
  persistence: json-files-with-write-then-rename
  testing: pytest-with-seeded-mock-executor
  mcp_awareness: structural-tool-permissions-alignment

first_slice_demo:
  scenario: github-actions-workflow-hardening
  target_file: .github/workflows/demo-ci.yml
  seeded_failure: permissions-write-all
  expected_repair: permissions-contents-read
  primary_recourse: repair-and-revalidate
  approval_gate: pre-side-effect-policy-driven

evidence_pack:
  posture: digest-indexed-and-unsigned
  verifier_scope:
    - schema-validation
    - digest-recomputation
    - referential-integrity
    - deterministic-check-replay
  verifier_exclusions:
    - no-agent-rerun
    - no-side-effect-replay
    - no-authenticity-claim
```

## Technical Scenarios

### Shared Architecture for Contract Authoring and Runtime Assurance

The strongest implementation is a contract-first delegation flow with a checkpointed runtime controller. Task Contract Studio owns contract creation and backend rendering. The Runtime owns policy checks, execution, validation, evidence, approvals, and recourse.

**Requirements:**

* Common task contract across multiple executors
* Explicit scope boundaries and tool permissions
* Machine-validatable outputs
* Evidence capture and provenance for each delegated task
* Automatic recourse when validation fails
* Optional human approval gates for selected tasks

**Preferred Approach:**

* Use a canonical JSON contract validated by JSON Schema draft 2020-12
* Add explicit task characteristics, trust requirements, delegation policy, and monitoring policy so the contract governs authority transfer and oversight instead of tools alone
* Render the canonical contract to two executor targets in the first slice:
  * strict structured LLM payload
  * Copilot CLI instruction pack
* Execute via a checkpointed controller with OPA for policy, OpenTelemetry for trace capture, typed validators for output checking, and a PROV-inspired evidence manifest for packaging
* Keep storage document-first and graph-friendly, not graph-first
* Treat decentralized markets, escrow, cryptographic proofs, and ledger settlement as future extensions rather than first-slice requirements

```text
plain-english task
  -> Task Contract Studio intake
  -> canonical task contract
  -> backend renderer
  -> Runtime request envelope
  -> pre-execution policy check
  -> optional human approval gate
  -> bounded execution
  -> trace and step journal capture
  -> output validation
  -> post-execution policy check
  -> recourse decision
  -> final evidence pack
  -> final outcome
```

**Implementation Details:**

Recommended ownership boundary:

* Task Contract Studio owns:
  * plain-English task intake
  * contract drafting and normalization
  * canonical contract schema publication
  * backend renderers
  * contract publication and preview
* Runtime owns:
  * runtime request envelope creation
  * policy evaluation
  * approval gates
  * executor invocation
  * tracing and journals
  * validators
  * recourse state machine
  * evidence pack assembly
  * final decisioning
* Shared artifacts both teams must align on:
  * canonical contract schema
  * runtime request envelope schema
  * policy decision schema
  * validator result schema
  * evidence manifest schema
  * recourse event schema
  * status enums and versioning policy

Proposed initial future repository structure:

```text
packages/
  contracts/
    task-contract.schema.json
    runtime-request.schema.json
    validator-result.schema.json
    evidence-manifest.schema.json
  studio/
    cli-or-app for contract authoring and rendering
  runtime/
    controller, policy adapter, validators, recourse engine
  verifier/
    independent evidence-pack verification CLI
examples/
  contracts/
  runs/
  evidence/
```

Recommended first demo slice:

* One Python workspace using `uv`
* One shared contract and evidence schema package authored in JSON Schema draft 2020-12
* One authoring flow from plain English to canonical contract
* Two backend renderers (MCP-aware tool permission mapping)
* One `pydantic_graph`-backed runtime controller with typed `BaseNode` phases and `PydanticAI Agent` for LLM invocation
* One Python-native policy engine behind a `PolicyEngine` protocol interface
* One policy-driven approval interrupt before the first side effect
* One deterministic seeded workflow fixture at `.github/workflows/demo-ci.yml`
* One intentional validation failure on `policy.github_actions.explicit_permissions` caused by top-level `permissions: write-all`
* One repair-and-revalidate recourse path
* One exported unsigned digest-indexed evidence pack with JSON checkpoint files
* One small independent verifier that replays only deterministic checks
* Four-tier pytest test suite: unit, integration (seeded mock executor), snapshot, verifier fixtures

### Runtime Control Primitive for the First Slice (Refined)

The strongest first-slice runtime is a hybrid: `pydantic_graph` as the typed state machine backbone with `PydanticAI Agent` for LLM invocation steps. This refines the earlier recommendation from a pure custom phase machine.

**Requirements:**

* Persist checkpoints between phases
* Express approvals, validator results, recourse, and evidence as first-class domain artifacts
* Keep runtime behavior easy to explain during a demo
* Leave room to grow into richer orchestration later

**Preferred Approach:**

* Implement each runtime phase as a typed `pydantic_graph` `BaseNode` dataclass with a `run()` method. Transitions are return type annotations, type-checked at compile time.
* Use `PydanticAI Agent` with typed `output_type` for the LLM invocation step (candidate generation and repair), providing structured output validation with automatic retry on validation failure.
* Use `pydantic_graph` `FileStatePersistence` for JSON-based checkpoint persistence, with write-then-rename atomicity.
* Use OpenTelemetry via Pydantic Logfire integration for span-level journaling and IDs.
* Policy, approval, evidence, and recourse remain custom `BaseNode` subclasses with purpose-built domain logic.

```text
@dataclass PolicyCheckNode(BaseNode) -> ApprovalNode | FailedNode
@dataclass ApprovalNode(BaseNode) -> ExecuteNode | FailedNode
@dataclass ExecuteNode(BaseNode) -> ValidateNode
@dataclass ValidateNode(BaseNode) -> RecourseNode | EvidencePackNode
@dataclass RecourseNode(BaseNode) -> ExecuteNode | FailedNode
@dataclass EvidencePackNode(BaseNode) -> End[FinalOutcome]
```

**Implementation Details:**

Why the `pydantic_graph` hybrid wins over pure custom:

* Each phase is still a readable Python dataclass, not hidden in a graph DSL — LangGraph's transparency concern does not apply
* Persistence, pause/resume, type-checked transitions, and mermaid diagram generation come for free instead of requiring custom implementation
* `PydanticAI Agent` provides structured LLM outputs with automatic retry on Pydantic validation failure — eliminating a significant chunk of custom code
* Natural Pydantic v2 alignment throughout — zero impedance mismatch with the domain models
* Ecosystem backing: 15.6k stars, 408 contributors, backed by the Pydantic team

Why this still differs from LangGraph:

* `pydantic_graph` nodes are plain Python dataclasses, not opaque graph vertices
* Edges are return type annotations, not a separate graph definition language
* No implicit message passing or channel system — explicit state mutations
* The governance story stays readable because domain concepts are first-class node types

When to revisit:

* Burr (Apache Incubating) is a credible alternative if the team prefers zero-dependency core and wants to avoid any coupling to the Pydantic team's agent framework
* LangGraph becomes attractive only if the runtime later needs concurrent branches, nested subgraphs, or long-lived multi-actor workflows

#### Considered Alternatives

Alternative 1: LangGraph Python for the first slice

* Rejected for the first slice because its graph-native execution model and node re-execution semantics reduce demo transparency: [runtime-controller-choice-research.md](../subagents/2026-03-19/runtime-controller-choice-research.md)

Alternative 2: Pure custom Python phase machine (no framework)

* Originally selected, now refined to the hybrid approach. A pure custom controller would work but requires building persistence, pause/resume, typed state management, transition logic, and visualization from scratch. `pydantic_graph` provides all of these with the same level of code readability: [orchestration-alternatives-2026-research.md](../subagents/2026-03-19/orchestration-alternatives-2026-research.md)

Alternative 3: Burr (Apache Incubating)

* Strong candidate with zero-dependency core, built-in telemetry UI, and pluggable persistence. Rejected as primary choice because `pydantic_graph` has a more natural Pydantic v2 fit and a larger community, but Burr is a credible fallback: [orchestration-alternatives-2026-research.md](../subagents/2026-03-19/orchestration-alternatives-2026-research.md)

### Policy Engine for the First Slice (Refined)

The first slice should use Python-native policy evaluation with Pydantic models, not OPA. This refines the earlier recommendation.

**Requirements:**

* Return structured decisions with violations and obligation lists, not just boolean allow/deny
* Produce serializable artifacts for the evidence pack
* Support one policy check in slice 1 with a clear upgrade path to richer policies

**Preferred Approach:**

* Implement a `PolicyEngine` protocol interface with a Python-native `PydanticPolicyEngine` for slice 1
* Policy functions return typed `PolicyResult` models with `decision`, `violations`, `obligations`, `policy_id`, and `policy_version`
* Migrate to regorus (Microsoft's embedded Rego evaluator with Python bindings) in slice 2+ when multiple policy checks justify declarative policy language

```python
class PolicyEngine(Protocol):
    def evaluate(self, policy_id: str, input_data: dict) -> PolicyResult: ...

class PydanticPolicyEngine:
    """Slice 1: Python-native policy evaluation."""
    def evaluate(self, policy_id: str, input_data: dict) -> PolicyResult:
        # Dispatch to registered policy functions
        ...
```

**Implementation Details:**

Why Python-native wins for slice 1:

* Zero new dependencies — no Rust compilation, no OPA server, no binary wheel compatibility
* One policy check detecting `permissions: write-all` in a YAML file does not justify learning Rego
* `PolicyResult` as a Pydantic model produces better evidence artifacts than raw OPA JSON
* Full IDE support and debuggability

Why regorus wins for slice 2+:

* Microsoft-maintained Rust-based Rego evaluator, OPA v1.2.0 compliant, 10× faster than OPA CLI
* Embedded evaluation via Python bindings (PyO3) — no server required
* Rego provides declarative policy separation from runtime code
* Same `PolicyEngine` protocol interface — runtime code does not change

#### Considered Alternatives

Alternative 1: OPA server for the first slice

* Previously selected, now rejected. Running or embedding a full Rego evaluator for one YAML key-value check adds unjustified operational complexity: [policy-engine-alternatives-research.md](../subagents/2026-03-19/policy-engine-alternatives-research.md)

Alternative 2: Cedar (Amazon's open-source policy language)

* Disqualified. Cedar returns only Allow/Deny plus determining policy IDs — cannot produce structured obligation lists. Its entity model (principal/action/resource) is a poor fit for static YAML analysis: [policy-engine-alternatives-research.md](../subagents/2026-03-19/policy-engine-alternatives-research.md)

Alternative 3: Oso (Polar language)

* Eliminated. Deprecated since Dec 2023, no active development, company pivoted to commercial SaaS: [policy-engine-alternatives-research.md](../subagents/2026-03-19/policy-engine-alternatives-research.md)

### MCP Structural Awareness (New)

The contract model should add MCP structural awareness in the first slice.

**Requirements:**

* Tool permissions should be machine-validatable at invocation time, not just authoring time
* Backend renderers should interoperate with MCP-compatible tool servers
* The cost should be low and backward-compatible

**Preferred Approach:**

* Extend `permissions.tools` from a flat string list to support both strings (shorthand) and MCP-compatible tool objects with `name` and optional `inputSchema`
* Add optional `mcp_server` metadata to `execution.backend_targets` entries
* Design the contract renderer interface so it can function as an MCP client

```json
{
  "permissions": {
    "tools": [
      "write",
      {"name": "shell", "inputSchema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}
    ]
  }
}
```

**Implementation Details:**

The MCP Host/Client/Server mapping aligns naturally:

* Runtime controller = MCP Host
* Backend renderer = MCP Client
* Executor backend = MCP Server

Copilot CLI's `--allow-tool`/`--deny-tool` flags already use naming conventions compatible with MCP tool names. This means first-slice MCP awareness costs very little but prevents a painful migration when full MCP support is added later.

A2A is deferred because it targets cross-network agent communication, which is not relevant to the first slice's single-workspace local execution model.

#### Considered Alternatives

Alternative 1: Defer MCP awareness entirely

* Rejected because every tool permission would become a custom string that must be retroactively mapped when MCP support is added. The cost of alignment now is minimal: [agent-protocol-interop-research.md](../subagents/2026-03-19/agent-protocol-interop-research.md)

Alternative 2: Add A2A support in the first slice

* Deferred. A2A's task lifecycle maps to taskos phases, but A2A requires HTTP/gRPC transports, authentication, and network-level discovery — premature for local execution: [agent-protocol-interop-research.md](../subagents/2026-03-19/agent-protocol-interop-research.md)

### Checkpoint Persistence (Resolved)

The checkpoint store is now resolved to JSON files.

**Preferred Approach:**

* Write each checkpoint and event as a separate JSON file under `.taskos/runs/{run_id}/`
* Use write-then-rename (`os.replace()`) for per-file atomicity on both POSIX and NTFS
* Checkpoints named `{seq}_{phase}.json`, events named `evt_{seq}_{type}.json`
* `meta.json` updated last as the phase commit marker

```text
.taskos/runs/{run_id}/
  checkpoints/
    001_created.json
    002_policy_checked.json
    003_awaiting_approval.json
    ...
  events/
    evt_001_policy_decision.json
    evt_002_approval_record.json
    ...
  meta.json
```

**Implementation Details:**

JSON files win because:

* Evidence pack assembly is zero-cost — checkpoint files are direct evidence artifacts
* The independent verifier can read checkpoints with Python stdlib `json` alone
* Human-readable without any tools — `cat` or `jq` is enough for demo inspection
* ~15-30 KB per run across ~15 files — SQLite's strengths are irrelevant at this scale

SQLite is deferred until the project needs multi-run orchestration or cross-run querying.

#### Considered Alternatives

Alternative 1: SQLite with WAL mode

* Rejected for slice 1. Not human-readable, requires extraction for evidence pack assembly, and couples the verifier to a storage implementation: [persistence-testing-research.md](../subagents/2026-03-19/persistence-testing-research.md)

Alternative 2: Hybrid (JSON files + SQLite index)

* Rejected as overengineered. One demo run has nothing to query across: [persistence-testing-research.md](../subagents/2026-03-19/persistence-testing-research.md)

### Testing Strategy (New)

The first slice should adopt a four-tier pytest approach.

**Tiers:**

1. **Unit tests** — Validators, policy checks, schema loading, Pydantic model serialization. Fast, pure, deterministic.
2. **Integration tests** — Full phase-machine flow with seeded mock executor (not a real LLM) and auto-approve fixtures. The most critical tier.
3. **Snapshot tests** — Evidence pack manifest structure via `syrupy`. Catches unintended format drift.
4. **Verifier tests** — Known-good and known-bad evidence pack fixtures via `pytest.mark.parametrize`. Proves verifier independence from runtime.

**Critical design decision:** Mock the LLM, seed the candidates. The demo harness seeds both the bad candidate (`permissions: write-all`) and the repaired candidate (`contents: read`). No live model calls in CI. Integration tests are deterministic, fast, free, and offline.

### Deterministic Demo Contract and Seeded Fixture

The first vertical slice should use one synthetic repository fragment that contains only `.github/workflows/demo-ci.yml`. The seeded failure is top-level `permissions: write-all`, and the accepted repair is an explicit workflow-level permissions map of `contents: read`.

**Requirements:**

* Demonstrate a real governance failure, not a generic syntax error
* Avoid any dependency on a live GitHub repository, secrets, or application code
* Keep the allowed edit scope visibly narrow
* Make validator pass and fail outcomes deterministic

**Preferred Approach:**

* Package the demo as a `seed/` and `expected/` fixture pair under a workflow-hardening example
* Add contract fields for fixture roots, target file, permitted edits, validator hooks, approval checkpoint semantics, recourse rules, and expected evidence artifacts
* Validate the repaired workflow through YAML parsing, allowed-path enforcement, and an exact permissions policy validator

```text
demo-fixtures/github-actions/workflow-hardening/
  seed/
    .github/workflows/demo-ci.yml
  expected/
    .github/workflows/demo-ci.yml
```

**Implementation Details:**

Deterministic acceptance logic:

* Only `.github/workflows/demo-ci.yml` may change
* The YAML must parse
* `permissions: write-all` and `permissions: read-all` must both be absent
* The top-level permissions map must be exactly `contents: read`
* The runtime must emit attempt-level validator reports, an approval record, a recourse record, and a final evidence manifest

This fixture is the strongest demo because the diff is legible on screen, the policy failure is real, and the repair does not require a broader repository context: [demo-contract-fixture-research.md](../subagents/2026-03-19/demo-contract-fixture-research.md)

#### Considered Alternatives

Alternative 1: A broader CI repair scenario with source code and tests

* Rejected because it dilutes the governed delegation story with unrelated repository behavior and makes the first slice less deterministic: [demo-contract-fixture-research.md](../subagents/2026-03-19/demo-contract-fixture-research.md)

### Evidence Pack and Verifier Boundary

The first slice should use a digest-indexed evidence manifest without mandatory signatures and an independent verifier that checks more than structure, but less than full replay.

**Requirements:**

* Let an external reviewer inspect the pack offline
* Prove internal integrity and key deterministic claims
* Avoid overclaiming authenticity or replaying nondeterministic execution
* Preserve a clean upgrade path to signed provenance later

**Preferred Approach:**

* Emit one manifest-centered bundle with digests for contract, outputs, approvals, validator reports, policy decisions, trace references, and recourse records
* Keep signatures optional and deferred to a later DSSE or in-toto style upgrade
* Make the Verifier validate schema, required artifacts, digests, referential integrity, output conformance, and a narrow set of deterministic replayable checks such as policy replay when exact inputs are packaged

```text
evidence-pack/
  manifest.json
  contract.json
  outputs/
  approvals/
  validations/
  recourse/
  trace/
```

**Implementation Details:**

Verifier boundaries for slice one:

* Should validate integrity, schema, and deterministic claims
* Should not re-run the agent, re-execute side-effecting tools, or claim producer authenticity for an unsigned pack
* Should report `authenticity_not_evaluated` explicitly so the assurance story remains honest

This is the right first-slice boundary because signed provenance only becomes materially stronger when the demo also carries a real trust-root story, which is out of scope for the initial hackathon slice: [evidence-verifier-boundary-research.md](../subagents/2026-03-19/evidence-verifier-boundary-research.md)

#### Considered Alternatives

Alternative 1: Signed manifest in the first slice

* Rejected because the added complexity would mostly fund key distribution and trust-root ceremony rather than stronger governed delegation evidence: [evidence-verifier-boundary-research.md](../subagents/2026-03-19/evidence-verifier-boundary-research.md)

Alternative 2: Structure-only verifier

* Rejected because it cannot independently confirm the pack's core pass claims and would collapse into metadata linting rather than meaningful verification: [evidence-verifier-boundary-research.md](../subagents/2026-03-19/evidence-verifier-boundary-research.md)

#### Considered Alternatives

Alternative 1: Separate per-project schemas

* Rejected because it duplicates authority and guarantees brittle integration between contract authoring and runtime interpretation: [shared-architecture-research.md](../subagents/2026-03-19/shared-architecture-research.md#L63)

Alternative 2: OpenAPI as the primary contract format

* Rejected because it models HTTP APIs well, not arbitrary delegated engineering work, and would pull the design toward service descriptions instead of governable task units: [task-contract-studio-research.md](../subagents/2026-03-19/task-contract-studio-research.md#L52)

Alternative 3: CUE as the primary contract language

* Rejected for the first hackathon slice because it is elegant but adds toolchain and onboarding cost that weakens delivery speed and demo explainability: [task-contract-studio-research.md](../subagents/2026-03-19/task-contract-studio-research.md#L49)

Alternative 4: Graph-first persistence

* Rejected because the first proof point is governed execution and evidence capture, not cross-run relationship analytics. Graph-friendly IDs are enough for now: [task-contract-studio-research.md](../subagents/2026-03-19/task-contract-studio-research.md#L330)

Alternative 5: Runtime with hidden retries and model-led recovery

* Rejected because it weakens inspectability and assurance. Recourse should be explicit, typed, and recorded as evidence: [assurance-runtime-research.md](../subagents/2026-03-19/assurance-runtime-research.md#L123)

Alternative 6: Temporal as the first hackathon orchestration platform

* Rejected for the first slice because it is stronger long term but heavier than needed for a demo. A checkpointed state machine or LangGraph-style runtime is more practical initially: [assurance-runtime-research.md](../subagents/2026-03-19/assurance-runtime-research.md#L88)

Alternative 7: LangGraph Python as the first runtime controller

* Rejected for the first slice because the domain is still a mostly linear governed execution flow, and `pydantic_graph` preserves the same readability as a custom controller while providing persistence, pause/resume, and visualization: [runtime-controller-choice-research.md](../subagents/2026-03-19/runtime-controller-choice-research.md) and [orchestration-alternatives-2026-research.md](../subagents/2026-03-19/orchestration-alternatives-2026-research.md)

Alternative 8: OPA as the first-slice policy engine

* Rejected for slice 1. One YAML key-value policy check does not justify learning Rego or running/embedding a Rego evaluator. Python-native policy with a `PolicyEngine` protocol preserves the upgrade path to regorus/Rego for slice 2+: [policy-engine-alternatives-research.md](../subagents/2026-03-19/policy-engine-alternatives-research.md)

Alternative 9: Cedar or Oso as policy engine

* Cedar disqualified — cannot return structured obligations, entity model mismatch. Oso eliminated — deprecated since Dec 2023: [policy-engine-alternatives-research.md](../subagents/2026-03-19/policy-engine-alternatives-research.md)

Alternative 10: SQLite for checkpoint persistence

* Rejected for slice 1. Not human-readable, requires extraction for evidence packs, couples verifier to storage implementation. JSON files are direct evidence artifacts: [persistence-testing-research.md](../subagents/2026-03-19/persistence-testing-research.md)

## Selected Approach

The selected approach is a contract-first, risk-adaptive delegation architecture with a `pydantic_graph`-backed assurance runtime.

This recommendation is reinforced by the DeepMind delegation paper review in [delegation-theory-research.md](../subagents/2026-03-19/delegation-theory-research.md#L31) and further strengthened by the refinement pass that resolved four previously open decisions and introduced three new recommendations.

Why this approach wins:

* It gives both projects a clear product identity without fragmenting the core model
* It allows the same delegated task to render to at least two execution backends, with MCP structural awareness for future interoperability
* It makes policy, validation, recourse, and evidence inspectable artifacts rather than opaque runtime behavior
* It now has a fully resolved first implementation boundary: `pydantic_graph` hybrid runtime, Python-native policy engine, JSON checkpoint persistence, MCP-aware contract schema, deterministic GitHub Actions least-privilege fixture, four-tier testing strategy, and digest-indexed evidence verification
* It supports delegation as a control problem under uncertainty, which is closer to the real failure modes than prompt orchestration alone
* It fits the repository reality, which is a greenfield hackathon effort rather than an integration project
* The `pydantic_graph` hybrid preserves demo transparency (dataclass nodes with `run()` methods) while eliminating significant custom infrastructure for persistence, pause/resume, and visualization

### Refinement Summary

The following decisions were refined or newly resolved in this pass:

| Decision | Original | Refined | Reference |
|---|---|---|---|
| Runtime controller | Pure custom phase machine | `pydantic_graph` hybrid + `PydanticAI Agent` | [orchestration-alternatives-2026-research.md](../subagents/2026-03-19/orchestration-alternatives-2026-research.md) |
| Policy engine | OPA (server or embedded) | Python-native Pydantic for slice 1, regorus for slice 2+ | [policy-engine-alternatives-research.md](../subagents/2026-03-19/policy-engine-alternatives-research.md) |
| Checkpoint persistence | Unresolved (JSON or SQLite) | JSON files with write-then-rename atomicity | [persistence-testing-research.md](../subagents/2026-03-19/persistence-testing-research.md) |
| Testing strategy | Absent | Four-tier pytest (unit, integration, snapshot, verifier) | [persistence-testing-research.md](../subagents/2026-03-19/persistence-testing-research.md) |
| MCP awareness | Not addressed | Structural tool permission alignment in slice 1 | [agent-protocol-interop-research.md](../subagents/2026-03-19/agent-protocol-interop-research.md) |
| A2A integration | Not addressed | Deferred to later slice | [agent-protocol-interop-research.md](../subagents/2026-03-19/agent-protocol-interop-research.md) |

The minimal credible end-to-end flow is:

1. Submit a plain-English engineering task
2. Generate and normalize a canonical task contract (with MCP-compatible tool permissions)
3. Render the contract for a chosen executor via MCP-aware renderer
4. Run pre-execution policy checks via `PolicyEngine` protocol
5. Insert approval if obligations require it (via `pydantic_graph` pause/resume)
6. Execute under bounded tools and scope (via `PydanticAI Agent` with typed `output_type`)
7. Capture traces and step journal entries (via Pydantic Logfire / OpenTelemetry)
8. Validate the candidate result
9. Trigger recourse on a deliberate failure
10. Export a JSON checkpoint-backed evidence pack and verify it independently

## Actionable Next Steps

1. Define and version the shared JSON Schema family first: task contract (with MCP-compatible `permissions.tools`), runtime envelope, policy decision, validator result, recourse event, and evidence manifest.
2. Scaffold a Python-first `uv` workspace with five packages: shared schemas, Task Contract Studio, Assurance Runtime (`pydantic_graph` + `PydanticAI`), Independent Verifier, and Shared Testkit.
3. Implement the `PolicyEngine` protocol interface and `PydanticPolicyEngine` for the slice 1 least-privilege policy check.
4. Implement the `pydantic_graph` phase machine with typed `BaseNode` dataclasses for each runtime phase.
5. Implement the selected demo fixture at `.github/workflows/demo-ci.yml` and seed `attempt_001` with `permissions: write-all` as the single deterministic policy failure.
6. Add one pre-side-effect approval checkpoint using `pydantic_graph` pause/resume that records approver identity, approved digest, decision, rationale, and timestamp into the evidence pack.
7. Implement JSON checkpoint persistence under `.taskos/runs/{run_id}/` with write-then-rename atomicity.
8. Implement the four-tier pytest test suite: unit tests for validators/policy, integration tests with seeded mock executor, snapshot tests for evidence manifests, and verifier fixture tests.
9. Build the Verifier CLI with digest validation plus replay of deterministic policy and schema checks.
