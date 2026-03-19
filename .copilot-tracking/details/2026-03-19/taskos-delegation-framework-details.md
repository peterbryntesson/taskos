<!-- markdownlint-disable-file -->
# Implementation Details: taskos AI Delegation Framework — First Slice

## Context Reference

Sources:
* .copilot-tracking/research/2026-03-19/ai-delegation-framework-research.md (primary research)
* .copilot-tracking/research/subagents/2026-03-19/ (18 subagent research documents)
* .copilot-tracking/research/2026-03-19/open-source-packages-research.md (package deferral decision)

## Implementation Phase 1: Workspace Foundation and Shared Schema Package

<!-- parallelizable: false -->

### Step 1.1: Initialize uv workspace with five-package structure

Create the repository scaffolding as a uv workspace with five packages: contracts (shared schemas), studio, runtime, verifier, and testkit.

Files:
* `pyproject.toml` — Root workspace manifest declaring uv workspace members
* `packages/contracts/pyproject.toml` — Shared schema package manifest
* `packages/studio/pyproject.toml` — Task Contract Studio package manifest
* `packages/runtime/pyproject.toml` — Assurance Runtime package manifest
* `packages/verifier/pyproject.toml` — Independent Verifier package manifest
* `packages/testkit/pyproject.toml` — Shared test fixtures and utilities manifest
* `packages/contracts/src/taskos_contracts/__init__.py` — Contracts package init
* `packages/studio/src/taskos_studio/__init__.py` — Studio package init
* `packages/runtime/src/taskos_runtime/__init__.py` — Runtime package init
* `packages/verifier/src/taskos_verifier/__init__.py` — Verifier package init
* `packages/testkit/src/taskos_testkit/__init__.py` — Testkit package init

Root `pyproject.toml` structure:

```toml
[project]
name = "taskos"
version = "0.1.0"
description = "AI Delegation Framework with contract-first governed execution"
requires-python = ">=3.12"

[tool.uv.workspace]
members = ["packages/*"]

[tool.ruff]
target-version = "py312"
line-length = 120

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM"]

[tool.pytest.ini_options]
testpaths = ["packages"]
asyncio_mode = "auto"
```

Each package `pyproject.toml` should:
* Declare `[project]` with name, version, Python requirement
* Reference `taskos-contracts` as a workspace dependency via `taskos-contracts = { workspace = true }`
* List package-specific dependencies
* Use `src/` layout with `[tool.setuptools.packages.find]` or `[build-system]` using hatchling

Package dependency graph:
```
contracts (no internal deps)
  ├── studio (depends on contracts)
  ├── runtime (depends on contracts)
  ├── verifier (depends on contracts)
  └── testkit (depends on contracts, runtime)
```

Success criteria:
* `uv sync --all-packages` completes without errors
* All five packages importable: `uv run python -c "import taskos_contracts, taskos_studio, taskos_runtime, taskos_verifier, taskos_testkit"`

Context references:
* implementation-stack-research.md (Lines 1-50) — Python-first stack selection
* implementation-stack-research.md (Lines 58-75) — uv workspace recommendation

Dependencies:
* uv installed and available on PATH
* Python 3.12+

### Step 1.2: Create JSON Schema family

Author six JSON Schema draft 2020-12 documents as the canonical shared contract package:

Files:
* `packages/contracts/schemas/task-contract.schema.json` — Canonical task contract
* `packages/contracts/schemas/runtime-request.schema.json` — Runtime request envelope
* `packages/contracts/schemas/policy-decision.schema.json` — Policy decision artifact
* `packages/contracts/schemas/validator-result.schema.json` — Validator result artifact
* `packages/contracts/schemas/evidence-manifest.schema.json` — Evidence pack manifest
* `packages/contracts/schemas/recourse-event.schema.json` — Recourse event record

**Task contract schema** required top-level sections (all required):
* `contract_version`, `contract_id`, `title`
* `intent` — objective, definition_of_done
* `task_characteristics` — criticality, uncertainty, verifiability, reversibility, contextuality, subjectivity
* `inputs` — task_brief
* `outputs` — deliverables, result_schema (embedded JSON Schema)
* `scope` — in_bounds, out_of_bounds, write_targets
* `permissions` — tools (string or MCP-compatible object array), network, side_effects, permitted_edits
* `delegation_policy` — autonomy_mode, subdelegation_allowed, authority_scope, responsibility_scope
* `trust_requirements` — minimum_trust_tier, required_capability_credentials
* `monitoring_policy` — target_level, observability_mode, transparency_level, topology, cadence
* `validation` — checks, fail_on, hooks (array of validator hook objects)
* `recourse` — on_validation_failure, on_tool_denial, on_ambiguity
* `approvals` — checkpoints (array of approval checkpoint objects)
* `evidence` — requirements array
* `budget` — max_runtime_seconds, max_steps
* `execution` — backend_targets, topology
* `fixtures` — fixture_root, seed_repo_root, expected_repo_root, target_file, working_copy_strategy
* `metadata` — created_at

MCP-aware `permissions.tools` schema:
```json
{
  "tools": {
    "type": "array",
    "items": {
      "oneOf": [
        { "type": "string" },
        {
          "type": "object",
          "properties": {
            "name": { "type": "string" },
            "description": { "type": "string" },
            "inputSchema": { "$ref": "https://json-schema.org/draft/2020-12/schema" }
          },
          "required": ["name"],
          "additionalProperties": false
        }
      ]
    }
  }
}
```

`execution.backend_targets` should support both string shorthand and object entries so the first slice can stay ergonomic while still carrying MCP metadata when present:

```json
{
  "backend_targets": {
    "type": "array",
    "items": {
      "oneOf": [
        { "type": "string" },
        {
          "type": "object",
          "properties": {
            "backend": { "type": "string" },
            "mcp_server": { "type": "string" },
            "mcp_server_config": {
              "type": "object",
              "additionalProperties": true
            }
          },
          "required": ["backend"],
          "additionalProperties": false
        }
      ]
    }
  }
}
```

`evidence-manifest.schema.json` should include shared-artifact provenance fields so the Runtime and Verifier can reason about compatibility explicitly:

* `manifest_version`
* `contract_version`
* `renderer_version`
* `runtime_version`
* `validator_versions` — object keyed by validator ID
* `policy_bundle_version`

Discrepancy references:
* DR-02: OpenTelemetry trace export format remains intentionally under-specified for slice 1 (see Planning Log)

Success criteria:
* Each schema document has `$schema: "https://json-schema.org/draft/2020-12/schema"` and valid `$id`
* Schemas validate against JSON Schema draft 2020-12 meta-schema
* Cross-references between schemas use `$ref` correctly
* Evidence manifest schema requires shared-artifact provenance fields
* Backend target schema supports MCP metadata without breaking string shorthand

Context references:
* task-contract-studio-research.md (Lines 150-200) — Required vs optional fields
* demo-contract-fixture-research.md (Lines 80-180) — Additional contract fields for fixtures, permitted_edits, hooks, approvals
* agent-protocol-interop-research.md (Lines 40-80) — MCP-compatible tool permission shape
* shared-architecture-research.md (Lines 140-200) — Shared artifact definitions

Dependencies:
* Step 1.1 completion (package structure exists)

### Step 1.3: Create Pydantic v2 model wrappers for all schemas

Implement typed Python models that wrap the JSON Schema family, with bidirectional schema generation.

Files:
* `packages/contracts/src/taskos_contracts/models/contract.py` — TaskContract model
* `packages/contracts/src/taskos_contracts/models/runtime_request.py` — RuntimeRequest model
* `packages/contracts/src/taskos_contracts/models/policy.py` — PolicyResult, Decision, Obligation, PolicyEngine protocol
* `packages/contracts/src/taskos_contracts/models/validation.py` — ValidatorResult model
* `packages/contracts/src/taskos_contracts/models/evidence.py` — EvidenceManifest model
* `packages/contracts/src/taskos_contracts/models/recourse.py` — RecourseEvent model
* `packages/contracts/src/taskos_contracts/models/approval.py` — ApprovalRecord model
* `packages/contracts/src/taskos_contracts/models/__init__.py` — Re-exports
* `packages/contracts/src/taskos_contracts/schema_loader.py` — Schema loading and validation utilities

Key design decisions:
* All models inherit from `pydantic.BaseModel` with `model_config = ConfigDict(strict=True)`
* `PolicyEngine` defined as `typing.Protocol` with `evaluate(policy_id: str, input_data: dict) -> PolicyResult`
* `Decision` as `str, Enum` with `ALLOW = "allow"`, `DENY = "deny"`
* `Obligation` model with `action`, `description`, `target` fields
* `PolicyResult` model with `decision`, `violations`, `obligations`, `policy_id`, `policy_version`
* `ToolPermission` model with `name`, optional `description`, and optional `input_schema`
* `BackendTarget` model with `backend`, optional `mcp_server`, and optional `mcp_server_config`
* `ApprovalRecord` model with `id`, `approver`, `approved_artifact_type`, `approved_artifact_path`, `approved_digest`, `decision`, `rationale`, `timestamp`
* `EvidenceManifest` model with `manifest_version`, `contract_version`, `renderer_version`, `runtime_version`, `validator_versions`, and `policy_bundle_version`
* Schema loader validates instances against JSON Schema files at runtime

Success criteria:
* `TaskContract.model_json_schema()` produces valid JSON Schema
* Round-trip serialization/deserialization for all models
* `PolicyEngine` protocol is implementable without inheritance
* Approval records can represent a pre-side-effect manifest approval cleanly

Context references:
* policy-engine-alternatives-research.md (Lines 50-100) — PolicyResult model shape
* approval-gate-research.md (Lines 80-100) — Approval record fields
* ai-delegation-framework-research.md (Lines 200-300) — Contract and manifest skeletons

Dependencies:
* Step 1.2 completion (JSON Schema files exist)

### Step 1.4: Create demo fixture files

Create the seeded failing workflow and expected repaired workflow for the GitHub Actions workflow-hardening demo.

Files:
* `demo-fixtures/github-actions/workflow-hardening/seed/.github/workflows/demo-ci.yml` — Seeded failing fixture
* `demo-fixtures/github-actions/workflow-hardening/expected/.github/workflows/demo-ci.yml` — Expected repaired fixture
* `demo-fixtures/github-actions/workflow-hardening/contract.json` — Demo task contract instance

Seed workflow (failing — `permissions: write-all`):
```yaml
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
```

Expected workflow (repaired — `contents: read`):
```yaml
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
```

The demo contract instance should be a valid JSON file conforming to `task-contract.schema.json` with:
* `contract_id: "demo_workflow_hardening_001"`
* `fixtures.target_file: ".github/workflows/demo-ci.yml"`
* `validation.hooks` referencing the three validators (yaml.parse, allowed_paths, explicit_permissions)
* `approvals.checkpoints` with one `approval.pre_apply_patch` gate

Success criteria:
* Seed YAML parses correctly and contains `permissions: write-all`
* Expected YAML parses correctly and contains `permissions: { contents: read }`
* Contract JSON validates against `task-contract.schema.json`

Context references:
* demo-contract-fixture-research.md (Lines 40-80) — Fixture layout
* demo-contract-fixture-research.md (Lines 100-200) — Contract additions for fixtures

Dependencies:
* Step 1.2 completion (contract schema exists for validation)

### Step 1.5: Validate phase — schema and build checks

Run schema validation of all JSON Schema files, validate demo contract against schema, run Pydantic model unit tests, and confirm uv workspace builds.

Validation commands:
* `uv sync --all-packages` — Build all packages
* `uv run pytest packages/contracts/tests/ -v` — Schema and model tests

## Implementation Phase 2: Task Contract Studio

<!-- parallelizable: true -->

### Step 2.1: Implement plain-English task intake and contract drafting

Create the intake module that accepts a plain-English task description and produces a draft TaskContract instance.

Files:
* `packages/studio/src/taskos_studio/intake.py` — Task intake and draft contract generation
* `packages/studio/src/taskos_studio/templates.py` — Contract templates for known task types

The intake module should:
* Accept a plain-English task brief string
* Optionally accept a task type hint (e.g., `"workflow-hardening"`)
* Return a draft `TaskContract` Pydantic model with sensible defaults for the identified task type
* For the first slice, the intake is a template-based system, not an LLM-driven one — templates map task types to pre-configured contract structures
* LLM-assisted intake is a future slice item

Success criteria:
* `intake("Fix the CI workflow so it uses least-privilege permissions", task_type="workflow-hardening")` returns a valid `TaskContract`
* Default values match the demo contract fixture

Context references:
* task-contract-studio-research.md (Lines 30-60) — Contract authoring approach
* shared-architecture-research.md (Lines 50-80) — Studio owns contract drafting

Dependencies:
* Phase 1 completion (shared contracts package)

### Step 2.2: Implement contract normalization and schema validation

Create the normalization module that validates and normalizes a draft contract against the canonical schema.

Files:
* `packages/studio/src/taskos_studio/normalize.py` — Contract normalization and validation

The normalize module should:
* Validate the contract JSON against `task-contract.schema.json` using `jsonschema`
* Normalize fields: ensure `contract_version` is set, `metadata.created_at` is ISO 8601, `permissions.tools` entries are consistently formatted, and `execution.backend_targets` entries are converted to canonical `BackendTarget` objects
* Return a validated, normalized `TaskContract` instance or raise a structured error

Success criteria:
* Invalid contracts raise `jsonschema.ValidationError` with clear path to the failing field
* Normalized contracts pass schema validation

Context references:
* task-contract-studio-research.md (Lines 150-200) — Required vs optional fields

Dependencies:
* Step 2.1 completion

### Step 2.3: Implement structured_llm backend renderer

Create the renderer that compiles a canonical contract into a strict JSON Schema output payload for LLM structured outputs.

Files:
* `packages/studio/src/taskos_studio/renderers/structured_llm.py` — Structured LLM renderer
* `packages/studio/src/taskos_studio/renderers/__init__.py` — Renderer registry

The renderer should:
* Accept a `TaskContract` instance
* Resolve the selected backend target from canonical `BackendTarget` entries, including optional `mcp_server` and `mcp_server_config`
* Produce a rendered instruction pack containing:
  * System prompt derived from contract intent, scope, and permission boundaries
  * `response_format` with `type: "json_schema"` and the contract's `outputs.result_schema` adapted for strict mode
  * Tool definitions filtered by `permissions.tools` allowlist
  * MCP connection metadata when the backend declares an `mcp_server`
* Apply OpenAI Structured Outputs constraints:
  * Root object schema only
  * All fields `required`
  * `additionalProperties: false` on all objects
  * Nullable unions for optional fields

Success criteria:
* Rendered output is a valid OpenAI-compatible structured output configuration
* Tool list matches exactly the contract's `permissions.tools` allowlist
* Response format schema passes strict mode constraints check

Context references:
* task-contract-studio-research.md (Lines 75-90) — OpenAI Structured Outputs constraints
* ai-delegation-framework-research.md (Lines 330-360) — Backend rendering strategy

Dependencies:
* Step 2.2 completion

### Step 2.4: Implement copilot_cli backend renderer

Create the renderer that compiles a canonical contract into a Copilot CLI instruction pack.

Files:
* `packages/studio/src/taskos_studio/renderers/copilot_cli.py` — Copilot CLI renderer

The renderer should:
* Accept a `TaskContract` instance
* Resolve backend target metadata so MCP-capable backends can be rendered with their server connection information
* Produce a rendered instruction pack containing:
  * Prompt string derived from contract intent and scope
  * `--allow-tool` flags for each permitted tool
  * `--deny-tool` flags for each out-of-bounds tool
  * Post-validation expectations (what the runtime should check after CLI execution)
* Map `permissions.tools` entries to Copilot CLI's `--allow-tool` format:
  * String tools: directly map (e.g., `"write"` → `--allow-tool='write'`)
  * MCP-compatible objects: map `name` field (e.g., `{"name": "shell", ...}` → `--allow-tool='shell'`)

Success criteria:
* Rendered output produces valid Copilot CLI command-line arguments
* Permission mapping is consistent with MCP tool name conventions

Context references:
* task-contract-studio-research.md (Lines 85-100) — Copilot CLI tool flags
* agent-protocol-interop-research.md (Lines 100-120) — MCP-to-CLI name mapping

Dependencies:
* Step 2.3 completion (shared renderer interface)

### Step 2.5: Implement MCP-aware tool permission mapping

Ensure the renderer interface supports both string shorthand and MCP-compatible tool objects in `permissions.tools`.

Files:
* `packages/studio/src/taskos_studio/renderers/tool_mapper.py` — Tool permission mapping utility

The tool mapper should:
* Accept `permissions.tools` as `list[str | ToolPermission]`
* Accept backend targets as `list[str | BackendTarget]`
* Normalize all tool entries to a canonical `ToolPermission` model (name, optional description, optional inputSchema)
* Provide methods to:
  * List allowed tool names
  * Look up a tool's inputSchema by name
  * Validate an invocation against the allowlist
  * Filter a list of discovered MCP tools against the contract's allowlist
  * Connect to an MCP-capable backend target, list tools, and filter the discovered set before rendering

Success criteria:
* String `"write"` and `{"name": "write"}` produce identical canonical form
* Tool not in allowlist is rejected
* MCP tool list filtering returns only permitted tools
* Backend targets with `mcp_server` metadata can drive a renderer-side connect/list/filter flow without changing the canonical contract shape

Context references:
* agent-protocol-interop-research.md (Lines 40-80) — MCP tool schema alignment

Dependencies:
* Step 2.1 completion

### Step 2.6: Add unit tests for Studio components

Files:
* `packages/studio/tests/test_intake.py`
* `packages/studio/tests/test_normalize.py`
* `packages/studio/tests/test_renderers.py`
* `packages/studio/tests/test_tool_mapper.py`

Validation commands:
* `uv run pytest packages/studio/tests/ -v`

## Implementation Phase 3: Assurance Runtime

<!-- parallelizable: true -->

### Step 3.1: Implement `pydantic_graph` phase machine with typed BaseNode subclasses

Create the core runtime controller as a set of typed `pydantic_graph` `BaseNode` dataclasses representing each runtime phase.

Files:
* `packages/runtime/src/taskos_runtime/phases/__init__.py` — Phase exports
* `packages/runtime/src/taskos_runtime/phases/policy_check.py` — PolicyCheckNode
* `packages/runtime/src/taskos_runtime/phases/approval.py` — ApprovalNode
* `packages/runtime/src/taskos_runtime/phases/execute.py` — ExecuteNode
* `packages/runtime/src/taskos_runtime/phases/validate.py` — ValidateNode
* `packages/runtime/src/taskos_runtime/phases/recourse.py` — RecourseNode
* `packages/runtime/src/taskos_runtime/phases/evidence_pack.py` — EvidencePackNode
* `packages/runtime/src/taskos_runtime/phases/failed.py` — FailedNode
* `packages/runtime/src/taskos_runtime/state.py` — RuntimeState dataclass
* `packages/runtime/src/taskos_runtime/controller.py` — Graph definition and run entry point

Phase machine topology (type-checked transitions):
```python
@dataclass
class PolicyCheckNode(BaseNode[RuntimeState, None, FinalOutcome]):
    async def run(self, ctx: GraphRunContext[RuntimeState]) -> ApprovalNode | FailedNode: ...

@dataclass
class ApprovalNode(BaseNode[RuntimeState, None, FinalOutcome]):
    async def run(self, ctx: GraphRunContext[RuntimeState]) -> ExecuteNode | FailedNode: ...

@dataclass
class ExecuteNode(BaseNode[RuntimeState, None, FinalOutcome]):
    async def run(self, ctx: GraphRunContext[RuntimeState]) -> ValidateNode: ...

@dataclass
class ValidateNode(BaseNode[RuntimeState, None, FinalOutcome]):
    async def run(self, ctx: GraphRunContext[RuntimeState]) -> RecourseNode | EvidencePackNode: ...

@dataclass
class RecourseNode(BaseNode[RuntimeState, None, FinalOutcome]):
    async def run(self, ctx: GraphRunContext[RuntimeState]) -> ExecuteNode | FailedNode: ...

@dataclass
class EvidencePackNode(BaseNode[RuntimeState, None, FinalOutcome]):
    async def run(self, ctx: GraphRunContext[RuntimeState]) -> End[FinalOutcome]: ...

@dataclass
class FailedNode(BaseNode[RuntimeState, None, FinalOutcome]):
    async def run(self, ctx: GraphRunContext[RuntimeState]) -> End[FinalOutcome]: ...
```

`RuntimeState` should be a dataclass containing:
* `contract: TaskContract`
* `run_id: str`
* `current_phase: str`
* `attempt_count: int`
* `policy_results: list[PolicyResult]`
* `approval_records: list[ApprovalRecord]`
* `validator_results: list[ValidatorResult]`
* `recourse_events: list[RecourseEvent]`
* `candidate_output: dict | None`
* `evidence_artifacts: list[str]`
* `checkpoint_dir: Path`

The controller module should:
* Define the `Graph` with all node types registered
* Provide `run_contract(contract: TaskContract, run_id: str) -> FinalOutcome` entry point
* Configure `FileStatePersistence` for JSON checkpoint persistence
* Use Pydantic Logfire for OpenTelemetry span creation

Discrepancy references:
* DD-01: Using `FileStatePersistence` from pydantic_graph instead of custom persistence (see Planning Log)

Success criteria:
* Graph type-checks with all transitions valid
* `Graph.mermaid_code()` produces expected state diagram
* Controller can be instantiated and graph can be iterated step-by-step

Context references:
* orchestration-alternatives-2026-research.md (Lines 80-150) — pydantic_graph node structure
* ai-delegation-framework-research.md (Lines 520-560) — Phase machine topology
* persistence-testing-research.md (Lines 80-120) — Checkpoint layout

Dependencies:
* Phase 1 completion (contracts package with all models)

### Step 3.2: Implement PolicyEngine protocol and PydanticPolicyEngine

Create the policy evaluation system for slice 1.

Files:
* `packages/runtime/src/taskos_runtime/policy/__init__.py` — Policy exports
* `packages/runtime/src/taskos_runtime/policy/engine.py` — PolicyEngine protocol and PydanticPolicyEngine
* `packages/runtime/src/taskos_runtime/policy/rules/__init__.py` — Policy rules registry
* `packages/runtime/src/taskos_runtime/policy/rules/github_actions.py` — Least-privilege permissions policy

`PydanticPolicyEngine` implementation:
```python
class PydanticPolicyEngine:
    def __init__(self) -> None:
        self._rules: dict[str, PolicyFunction] = {}

    def register(self, policy_id: str, func: PolicyFunction) -> None:
        self._rules[policy_id] = func

    def evaluate(self, policy_id: str, input_data: dict) -> PolicyResult:
        rule = self._rules.get(policy_id)
        if rule is None:
            raise ValueError(f"Unknown policy: {policy_id}")
        return rule(input_data)
```

The `github_actions.py` rule should:
* Parse the workflow YAML
* Check for `permissions: write-all` or `permissions: read-all` at the top level
* Return `DENY` with `Obligation(action="replace_permissions", target=".permissions", description="Replace write-all with least-privilege contents:read")`
* Return `ALLOW` when explicit per-scope permissions are present

Success criteria:
* `engine.evaluate("github-actions-least-privilege-v1", {"workflow": seed_yaml})` returns `DENY` with obligations
* `engine.evaluate("github-actions-least-privilege-v1", {"workflow": expected_yaml})` returns `ALLOW`
* `PolicyResult` serializes to valid JSON for evidence

Context references:
* policy-engine-alternatives-research.md (Lines 50-100) — Python-native PolicyResult implementation
* ai-delegation-framework-research.md (Lines 575-620) — PolicyEngine protocol design

Dependencies:
* Phase 1 completion

### Step 3.3: Implement approval gate node with pydantic_graph pause/resume

Create the ApprovalNode that pauses the graph run for human approval and records the decision.

Files:
* `packages/runtime/src/taskos_runtime/phases/approval.py` — ApprovalNode implementation
* `packages/runtime/src/taskos_runtime/approval.py` — Approval interaction handler (CLI-based)

The ApprovalNode should:
* Check if contract requires approval at this checkpoint
* If approval required: compute a side-effect manifest digest (SHA-256 of a canonical JSON document listing intended target files, allowed operation types, and policy obligations), display the side-effect summary to operator, and pause graph execution via `pydantic_graph` persistence mechanism
* On resume with approval input: create `ApprovalRecord` with approver identity, approved artifact type `side_effect_manifest`, approved artifact path, approved digest, decision (approve/reject), rationale, and timestamp
* If approved: transition to `ExecuteNode`
* If rejected: transition to `FailedNode`

The CLI approval handler should:
* Display: contract title, proposed side effects summary, approving digest, policy obligations
* Prompt: `Approve? [yes/no/reason]:` via stdin
* Record: timestamp, approver (from environment or `whoami`), decision, rationale

Success criteria:
* Graph pause/resume cycle maintains full state across serialization boundary
* ApprovalRecord includes all required fields
* Rejected approval transitions to FailedNode with recorded rationale
* Approved digest matches the packaged side-effect manifest artifact used later by the verifier

Context references:
* approval-gate-research.md (Lines 80-130) — Approval placement and semantics
* demo-contract-fixture-research.md (Lines 130-160) — Approval checkpoint shape

Dependencies:
* Step 3.1 completion

### Step 3.4: Implement execution node with PydanticAI Agent

Create the ExecuteNode that uses `PydanticAI Agent` to generate candidate outputs with typed structured output.

Files:
* `packages/runtime/src/taskos_runtime/phases/execute.py` — ExecuteNode implementation
* `packages/runtime/src/taskos_runtime/executor.py` — Executor abstraction (protocol + implementations)

The ExecuteNode should:
* Load the rendered instruction pack from the Studio renderer
* Load the approved side-effect manifest and enforce its target-file and operation bounds during execution
* Configure a `PydanticAI Agent` with:
  * `output_type` matching the contract's `outputs.result_schema` as a Pydantic model
  * System prompt from the rendered instruction pack
  * Tools filtered by the contract's `permissions.tools` allowlist
  * Automatic retry on Pydantic validation failure
* For the demo/test path: use `TestModel` from PydanticAI (seeded mock executor) instead of a real LLM
* Store the candidate output in `RuntimeState.candidate_output`
* Compute and persist a candidate patch digest after generation for evidence, but not as the approval artifact for slice 1
* Transition to `ValidateNode`

Executor protocol:
```python
class Executor(Protocol):
    async def execute(self, instruction_pack: InstructionPack, contract: TaskContract) -> dict: ...

class SeededMockExecutor:
    """For tests — returns pre-configured responses based on attempt count."""
    def __init__(self, responses: list[dict]) -> None: ...
    async def execute(self, instruction_pack: InstructionPack, contract: TaskContract) -> dict: ...
```

Success criteria:
* SeededMockExecutor returns the bad candidate (write-all) on attempt 1 and good candidate (contents: read) on attempt 2
* PydanticAI Agent validates output against typed model before returning
* Executor protocol is swappable without runtime code changes

Context references:
* orchestration-alternatives-2026-research.md (Lines 100-130) — PydanticAI Agent features
* persistence-testing-research.md (Lines 120-150) — Seeded mock executor strategy

Dependencies:
* Step 3.1, Step 3.3 completion

### Step 3.5: Implement JSON checkpoint persistence

Create the persistence layer that writes checkpoints and events as JSON files under `.taskos/runs/{run_id}/`.

Files:
* `packages/runtime/src/taskos_runtime/persistence.py` — Checkpoint persistence implementation

The persistence module should:
* Create directory structure: `.taskos/runs/{run_id}/checkpoints/`, `.taskos/runs/{run_id}/events/`, `.taskos/runs/{run_id}/meta.json`
* Write checkpoints as `{seq}_{phase}.json` with three-digit zero-padded sequence numbers
* Write events as `evt_{seq}_{type}.json`
* Use write-then-rename atomicity: serialize → write to `.tmp` → `os.replace()` to final path
* Update `meta.json` last as the phase commit marker
* Generate run IDs as ISO 8601 timestamp + short random suffix: `20260319T143022Z_a1b2c3`
* Serialize with `json.dumps(data, indent=2, sort_keys=True).encode("utf-8")`

Integration with `pydantic_graph`:
* Implement or configure `FileStatePersistence` to use the `.taskos/runs/{run_id}/` structure
* Ensure `pydantic_graph` pause/resume reads from and writes to this directory

Success criteria:
* Checkpoint files are human-readable JSON
* `os.replace()` atomicity verified on target platform
* `meta.json` always reflects the most recently committed phase
* Checkpoint directory structure matches the documented layout

Context references:
* persistence-testing-research.md (Lines 40-80) — JSON file decision and layout
* ai-delegation-framework-research.md (Lines 700-730) — Checkpoint layout and naming

Dependencies:
* Step 3.1 completion

### Step 3.6: Implement validation nodes

Create the validators that check execution outputs against the contract's validation requirements.

Files:
* `packages/runtime/src/taskos_runtime/validators/__init__.py` — Validator exports
* `packages/runtime/src/taskos_runtime/validators/yaml_parse.py` — YAML parse validator
* `packages/runtime/src/taskos_runtime/validators/allowed_paths.py` — Allowed-paths-only validator
* `packages/runtime/src/taskos_runtime/validators/github_actions.py` — Explicit permissions validator
* `packages/runtime/src/taskos_runtime/validators/runner.py` — Validator runner that executes all hooks

Each validator should:
* Accept the candidate output and contract context
* Return a `ValidatorResult` with `validator_id`, `result` (pass/fail), `details`, `severity`, `artifact_path`
* Be registered by `validation.hooks[].id` from the contract

The ValidateNode should:
* Load validator hooks from the contract
* Run each validator in sequence
* Collect all `ValidatorResult` objects
* If any `severity: "error"` validator fails → transition to `RecourseNode`
* If all pass → transition to `EvidencePackNode`

Specific validators for the demo:
* `yaml.parse` — Ensure output YAML is valid
* `policy.allowed_paths_only` — Ensure only `write_targets` files were modified
* `policy.github_actions.explicit_permissions` — Ensure `write-all`/`read-all` absent, explicit permissions map present

Success criteria:
* Seed fixture fails `explicit_permissions` validator
* Expected fixture passes all three validators
* Each validator produces a serializable `ValidatorResult`

Context references:
* demo-contract-fixture-research.md (Lines 100-150) — Validator hooks definition
* ai-delegation-framework-research.md (Lines 780-810) — Deterministic acceptance logic

Dependencies:
* Step 3.1 completion

### Step 3.7: Implement recourse state machine

Create the RecourseNode that handles validation failures with typed recourse strategies.

Files:
* `packages/runtime/src/taskos_runtime/phases/recourse.py` — RecourseNode implementation
* `packages/runtime/src/taskos_runtime/recourse.py` — Recourse strategy registry

The RecourseNode should:
* Examine validation failures and contract recourse rules
* Select the appropriate strategy:
  * `retry_with_tighter_constraints` — Re-execute with additional constraints from validation feedback
  * `escalate_to_human` — Pause for human intervention
* Record a `RecourseEvent` with type, trigger, source_attempt_id, and result_attempt_id
* Increment `RuntimeState.attempt_count`
* Check budget limits (`max_steps`, `max_runtime_seconds`) before retrying
* If budget exceeded → transition to `FailedNode`
* If retry → transition to `ExecuteNode`

For the demo scenario:
* Attempt 1 fails `explicit_permissions` → recourse selects `retry_with_tighter_constraints`
* Tighter constraints include obligation from policy: "replace write-all with contents:read"
* Attempt 2 receives the repaired fixture and passes validation

Success criteria:
* RecourseEvent records complete trigger chain
* Budget enforcement prevents infinite loops
* Recourse events serialize to evidence-compatible JSON

Context references:
* ai-delegation-framework-research.md (Lines 260-280) — Recourse patterns in contract skeleton
* demo-contract-fixture-research.md (Lines 40-60) — Repair and revalidate flow

Dependencies:
* Step 3.6 completion

### Step 3.8: Implement evidence pack assembly and manifest generation

Create the EvidencePackNode that assembles the final evidence pack with a digest-indexed manifest.

Files:
* `packages/runtime/src/taskos_runtime/phases/evidence_pack.py` — EvidencePackNode implementation
* `packages/runtime/src/taskos_runtime/evidence.py` — Evidence assembly utilities

The evidence assembly should:
* Create evidence pack directory structure:
  ```
  evidence-pack/
    manifest.json
    contract.json
    side_effect_manifest.json
    outputs/
    approvals/
    validations/
    recourse/
    trace/
  ```
* Copy all evidence artifacts (contract, outputs, approvals, validations, recourse records, trace bundle) into the pack
* Compute SHA-256 digests for each artifact
* Generate `manifest.json` conforming to `evidence-manifest.schema.json` with:
  * Manifest version plus contract, renderer, runtime, validator, and policy bundle versions
  * Task ID, attempt ID, status
  * Contract reference with digest
  * Side-effect manifest reference with digest
  * Policy check results with digests
  * Trace reference with digest
  * Validation results with digests
  * Recourse records
  * Approval records
  * Attestation chain (delegator → delegatee authority mapping)
  * Authority transfer record
  * Provenance (activity_id, agents)
* Reserve extension points for future DSSE/in-toto signatures (empty `signatures` array)

Success criteria:
* All artifact digests match recomputed digests
* Manifest validates against `evidence-manifest.schema.json`
* Pack is self-contained and portable (no external references)
* Manifest carries explicit version provenance for shared artifacts

Context references:
* evidence-verifier-boundary-research.md (Lines 50-80) — Manifest-centered bundle
* ai-delegation-framework-research.md (Lines 280-320) — Evidence manifest skeleton

Dependencies:
* Steps 3.2-3.7 completion

### Step 3.9: Add unit tests for runtime components

Files:
* `packages/runtime/tests/test_phases.py` — Phase transition tests
* `packages/runtime/tests/test_policy.py` — Policy engine tests
* `packages/runtime/tests/test_validators.py` — Validator tests
* `packages/runtime/tests/test_persistence.py` — Checkpoint persistence tests
* `packages/runtime/tests/test_recourse.py` — Recourse strategy tests
* `packages/runtime/tests/test_evidence.py` — Evidence assembly tests

Validation commands:
* `uv run pytest packages/runtime/tests/ -v`

## Implementation Phase 4: Independent Verifier

<!-- parallelizable: true -->

### Step 4.1: Implement verifier CLI skeleton

Create the verifier as a standalone CLI tool that accepts an evidence pack path and produces a verification report.

Files:
* `packages/verifier/src/taskos_verifier/__main__.py` — CLI entry point
* `packages/verifier/src/taskos_verifier/cli.py` — Click-based CLI commands
* `packages/verifier/src/taskos_verifier/report.py` — VerificationReport model

CLI interface:
```
taskos-verify <evidence-pack-path> [--output json|text] [--strict]
```

The CLI should:
* Accept a path to an evidence pack directory or zip
* Load the manifest
* Run all verification checks
* Output a structured `VerificationReport` with per-check results
* Exit with 0 on pass, 1 on integrity failure, 2 on deterministic check failure

`VerificationReport` model:
* `pack_path`, `manifest_version`, `task_id`, `attempt_id`
* `checks: list[CheckResult]` — each with `check_id`, `status` (pass/fail/skipped), `details`
* `overall_status` (pass/fail)
* `authenticity_status: "not_evaluated"` — explicit honesty about unsigned packs

Success criteria:
* CLI is installable as `taskos-verify` via uv
* Help text documents all options
* Returns structured output in both JSON and human-readable formats

Context references:
* evidence-verifier-boundary-research.md (Lines 40-50) — Verifier scope
* ai-delegation-framework-research.md (Lines 830-850) — Verifier CLI description

Dependencies:
* Phase 1 completion

### Step 4.2: Implement schema validation checks

Files:
* `packages/verifier/src/taskos_verifier/checks/schema.py` — Schema validation checks

Schema checks should:
* Validate manifest against `evidence-manifest.schema.json`
* Validate contract artifact against `task-contract.schema.json`
* Validate packaged side-effect manifest against its schema or embedded manifest shape rules
* Validate each policy decision against `policy-decision.schema.json`
* Validate each validator result against `validator-result.schema.json`
* Report per-artifact schema validation results

Success criteria:
* Known-good packs pass all schema checks
* Known-bad packs (invalid manifest) fail with specific check ID and details

Context references:
* evidence-verifier-boundary-research.md (Lines 100-120) — Schema validation as first verifier tier

Dependencies:
* Step 4.1 completion

### Step 4.3: Implement digest recomputation and integrity verification

Files:
* `packages/verifier/src/taskos_verifier/checks/digest.py` — Digest verification checks

Digest checks should:
* For each artifact referenced in the manifest with a `sha256` field:
  * Read the artifact file from the evidence pack
  * Compute SHA-256 digest
  * Compare against the manifest-declared digest
* Report each match or mismatch

Success criteria:
* Tampered artifacts (one byte changed) are detected
* Missing artifacts are reported as failures
* All digests in known-good packs match

Context references:
* evidence-verifier-boundary-research.md (Lines 80-100) — Digest recomputation requirement

Dependencies:
* Step 4.1 completion

### Step 4.4: Implement referential integrity checks

Files:
* `packages/verifier/src/taskos_verifier/checks/referential.py` — Referential integrity checks

Referential checks should:
* Verify all `artifact` paths in the manifest point to existing files in the pack
* Verify `contract.id` in the manifest matches `contract_id` in the referenced contract file
* Verify `task_id` and `attempt_id` are consistently referenced across manifest, policy results, and validator results
* Verify approval digests match the packaged side-effect manifest artifact they reference
* Verify manifest version fields are present for contract, renderer, runtime, validators, and policy bundle

Success criteria:
* Missing artifact references detected
* ID mismatches detected
* Known-good packs pass all referential checks

Context references:
* evidence-verifier-boundary-research.md (Lines 100-130) — Referential integrity as verifier tier

Dependencies:
* Step 4.1 completion

### Step 4.5: Implement deterministic replay allowlist

Files:
* `packages/verifier/src/taskos_verifier/checks/replay.py` — Deterministic replay checks

Deterministic replay checks (the allowlist):
* **JSON Schema validation replay**: Re-validate the packaged output against the contract's `outputs.result_schema`
* **Policy decision replay**: Re-run the policy evaluation against the packaged policy input snapshot and verify the decision matches
* **Path-scope enforcement**: Verify that all changed files are within the contract's `scope.write_targets`
* **Approval-target digest matching**: Verify the approved digest matches the packaged side-effect manifest that governed the accepted execution

Checks explicitly excluded from replay:
* No agent re-execution
* No side-effect replay
* No authenticity claims for unsigned packs

Success criteria:
* Policy replay produces the same decision as the packaged result
* Schema replay catches outputs that fail the contract's result schema
* Path-scope check catches outputs that modify out-of-bounds files

Context references:
* evidence-verifier-boundary-research.md (Lines 130-170) — Selective replay boundaries

Dependencies:
* Step 4.2, 4.3, 4.4 completion

### Step 4.6: Add unit tests for verifier components

Files:
* `packages/verifier/tests/test_schema_checks.py`
* `packages/verifier/tests/test_digest_checks.py`
* `packages/verifier/tests/test_referential_checks.py`
* `packages/verifier/tests/test_replay_checks.py`
* `packages/verifier/tests/test_cli.py`

Validation commands:
* `uv run pytest packages/verifier/tests/ -v`

## Implementation Phase 5: End-to-End Integration and Demo

<!-- parallelizable: false -->

### Step 5.1: Wire Studio → Runtime → Verifier end-to-end flow

Create the integration layer that ties all packages into a complete demo pipeline.

Files:
* `packages/runtime/src/taskos_runtime/pipeline.py` — End-to-end pipeline orchestrator
* `demo.py` — Root-level demo entry point

The pipeline should:
1. Load the demo contract from `demo-fixtures/github-actions/workflow-hardening/contract.json`
2. Normalize via Studio
3. Render instruction pack for `structured_llm` backend
4. Create runtime request envelope
5. Run the full runtime graph:
   a. PolicyCheckNode detects `write-all` → DENY with obligations
   b. ApprovalNode pauses for human approval (auto-approve in integration tests)
   c. ExecuteNode produces bad candidate (attempt 1)
   d. ValidateNode fails on explicit_permissions
   e. RecourseNode selects retry_with_tighter_constraints
   f. ExecuteNode produces good candidate (attempt 2)
   g. ValidateNode passes all checks
   h. EvidencePackNode assembles the pack
6. Run verifier on the produced evidence pack
7. Report final status

Success criteria:
* Full pipeline completes with `status: "accepted"`
* Evidence pack passes independent verification
* Two attempts recorded, one recourse event, one approval record

Context references:
* ai-delegation-framework-research.md (Lines 925-960) — Minimal credible end-to-end flow
* shared-architecture-research.md (Lines 80-120) — Control flow narrative

Dependencies:
* Phases 2, 3, 4 completion

### Step 5.2: Implement integration tests with seeded mock executor

Create integration tests that exercise the full pipeline without live LLM calls.

Files:
* `packages/testkit/src/taskos_testkit/fixtures.py` — Shared test fixtures (contracts, seeded responses, auto-approve)
* `packages/testkit/src/taskos_testkit/mock_executor.py` — SeededMockExecutor implementation
* `tests/integration/test_full_pipeline.py` — Full pipeline integration test
* `tests/integration/conftest.py` — Integration test configuration

The integration test should:
* Use `SeededMockExecutor` with two responses:
  * Response 1: Produces workflow with `permissions: write-all` (fails validation)
  * Response 2: Produces workflow with `permissions: { contents: read }` (passes validation)
* Use `AutoApprover` fixture that automatically approves at the approval gate
* Assert the full pipeline produces a valid evidence pack with correct status
* Assert exactly 2 execution attempts and 1 recourse event

Success criteria:
* Test passes deterministically with no network calls
* Test runs in under 5 seconds
* Test produces a real evidence pack that could be inspected manually

Context references:
* persistence-testing-research.md (Lines 110-140) — Integration test strategy with seeded mock

Dependencies:
* Step 5.1 completion

### Step 5.3: Implement snapshot tests for evidence manifest structure

Create snapshot tests that capture the evidence manifest JSON structure for regression detection.

Files:
* `tests/integration/test_evidence_snapshots.py` — Snapshot tests using syrupy

The snapshot tests should:
* Run the full pipeline with seeded executor
* Capture the `manifest.json` structure (with dynamic fields like timestamps and digests normalized)
* Compare against stored snapshots
* Fail on unexpected structural changes to the evidence format

Success criteria:
* Snapshot file created on first run
* Snapshot comparison catches unintended manifest structure changes
* Dynamic fields (timestamps, digests, run_ids) are normalized before comparison

Context references:
* persistence-testing-research.md (Lines 140-160) — Snapshot testing with syrupy

Dependencies:
* Step 5.2 completion

### Step 5.4: Implement verifier fixture tests

Create parameterized tests with known-good and known-bad evidence packs.

Files:
* `tests/integration/test_verifier_fixtures.py` — Verifier fixture tests
* `tests/fixtures/evidence-packs/good-pack/` — Known-good evidence pack
* `tests/fixtures/evidence-packs/bad-digest-pack/` — Pack with tampered digest
* `tests/fixtures/evidence-packs/bad-schema-pack/` — Pack with invalid schema
* `tests/fixtures/evidence-packs/bad-referential-pack/` — Pack with broken references

The fixture tests should:
* Use `pytest.mark.parametrize` over the fixture directory
* For each known-good pack: assert all checks pass
* For each known-bad pack: assert the specific expected check fails
* Prove verifier independence from runtime (verifier reads packs without importing runtime)

Success criteria:
* Good packs pass all checks
* Each bad pack fails at exactly the expected check
* Verifier imports only from `taskos_contracts` and `taskos_verifier`, not `taskos_runtime`

Context references:
* persistence-testing-research.md (Lines 150-170) — Verifier fixture test strategy

Dependencies:
* Step 5.2, Step 4.6 completion

### Step 5.5: Create demo runner script

Create a user-facing demo script that runs the full scenario interactively.

Files:
* `demo.py` — Interactive demo runner

The demo script should:
* Print each phase transition with clear labels
* Display the policy check result with violations and obligations
* Pause at the approval gate and wait for user input
* Show the validation failure and recourse decision
* Show the successful repair and final acceptance
* Print the evidence pack location and verification result
* Support `--auto-approve` flag for non-interactive runs

Success criteria:
* Running `uv run python demo.py` demonstrates the complete governed delegation flow
* Running `uv run python demo.py --auto-approve` runs non-interactively for CI
* Output is legible and explains the governance story

Context references:
* demo-contract-fixture-research.md (Lines 30-40) — Demo narrative
* ai-delegation-framework-research.md (Lines 925-960) — End-to-end flow listing

Dependencies:
* Step 5.1 completion

## Implementation Phase 6: Final Validation

<!-- parallelizable: false -->

### Step 6.1: Run full project validation

Execute all validation commands for the project:
* `uv run ruff check .` — Lint all Python files
* `uv run ruff format --check .` — Verify formatting
* `uv sync --all-packages` — Build all packages
* `uv run pytest -v` — Run all tests (unit, integration, snapshot, verifier)

### Step 6.2: Fix minor validation issues

Iterate on lint errors, build warnings, and test failures. Apply fixes directly when corrections are straightforward and isolated.

### Step 6.3: Report blocking issues

When validation failures require changes beyond minor fixes:
* Document the issues and affected files
* Provide the user with next steps
* Recommend additional research and planning rather than inline fixes
* Avoid large-scale refactoring within this phase

## Dependencies

* Python 3.12+
* uv (workspace manager)
* pydantic >= 2.0
* pydantic-ai (Agent + pydantic_graph)
* jsonschema
* pyyaml
* ruff
* pytest + pytest-asyncio
* syrupy
* click
* opentelemetry-api + opentelemetry-sdk
* pydantic-logfire

## Success Criteria

* Full pipeline runs the demo scenario from plain-English task to verified evidence pack
* Four-tier test suite passes: unit, integration, snapshot, verifier fixtures
* `uv run ruff check .` and `uv run ruff format --check .` pass with zero errors
* All packages build and sync without errors
