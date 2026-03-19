<!-- markdownlint-disable-file -->
# Release Changes: taskos AI Delegation Framework — First Slice

**Related Plan**: taskos-delegation-framework-plan.instructions.md
**Implementation Date**: 2026-03-19

## Summary

Implementation of the taskos AI Delegation Framework workspace foundation and shared schema package (Phase 1). Establishes the uv workspace scaffolding with five packages, canonical JSON Schema family, Pydantic v2 model wrappers, and demo fixture files for the GitHub Actions workflow-hardening scenario.

## Changes

### Added

* `pyproject.toml` — Root workspace manifest with uv workspace members, ruff config, pytest config
* `packages/contracts/pyproject.toml` — Shared contracts package manifest (pydantic, jsonschema deps)
* `packages/studio/pyproject.toml` — Task Contract Studio package manifest (depends on contracts)
* `packages/runtime/pyproject.toml` — Assurance Runtime package manifest (depends on contracts, pydantic-ai, pydantic-graph, pyyaml, opentelemetry)
* `packages/verifier/pyproject.toml` — Independent Verifier package manifest (depends on contracts, click)
* `packages/testkit/pyproject.toml` — Shared testkit package manifest (depends on contracts, runtime, pytest, syrupy)
* `packages/contracts/src/taskos_contracts/__init__.py` — Contracts package init
* `packages/studio/src/taskos_studio/__init__.py` — Studio package init
* `packages/runtime/src/taskos_runtime/__init__.py` — Runtime package init
* `packages/verifier/src/taskos_verifier/__init__.py` — Verifier package init
* `packages/testkit/src/taskos_testkit/__init__.py` — Testkit package init
* `packages/contracts/schemas/task-contract.schema.json` — Canonical task contract JSON Schema (MCP-aware tools and backend_targets)
* `packages/contracts/schemas/runtime-request.schema.json` — Runtime request envelope schema
* `packages/contracts/schemas/policy-decision.schema.json` — Policy decision artifact schema
* `packages/contracts/schemas/validator-result.schema.json` — Validator result artifact schema
* `packages/contracts/schemas/evidence-manifest.schema.json` — Evidence manifest schema with provenance fields
* `packages/contracts/schemas/recourse-event.schema.json` — Recourse event record schema
* `packages/contracts/src/taskos_contracts/schema_loader.py` — Schema loading and validation utilities
* `packages/contracts/src/taskos_contracts/models/__init__.py` — Model re-exports
* `packages/contracts/src/taskos_contracts/models/contract.py` — TaskContract Pydantic model
* `packages/contracts/src/taskos_contracts/models/runtime_request.py` — RuntimeRequest model
* `packages/contracts/src/taskos_contracts/models/policy.py` — PolicyResult, Decision, Obligation, PolicyEngine protocol
* `packages/contracts/src/taskos_contracts/models/validation.py` — ValidatorResult model
* `packages/contracts/src/taskos_contracts/models/evidence.py` — EvidenceManifest model
* `packages/contracts/src/taskos_contracts/models/recourse.py` — RecourseEvent model
* `packages/contracts/src/taskos_contracts/models/approval.py` — ApprovalRecord model
* `demo-fixtures/github-actions/workflow-hardening/seed/.github/workflows/demo-ci.yml` — Seed fixture with permissions: write-all
* `demo-fixtures/github-actions/workflow-hardening/expected/.github/workflows/demo-ci.yml` — Expected repaired fixture with permissions: contents: read
* `demo-fixtures/github-actions/workflow-hardening/contract.json` — Demo task contract instance validated against schema
* `packages/contracts/tests/__init__.py` — Test package init
* `packages/contracts/tests/conftest.py` — Test configuration and shared fixtures
* `packages/contracts/tests/test_schemas.py` — Schema loading, meta-schema validation, and demo contract tests
* `packages/contracts/tests/test_models.py` — Pydantic model round-trip, PolicyEngine protocol, and contract model tests

### Modified

* `pyproject.toml` — Added `import_mode = "importlib"` removed — test dir `__init__.py` files removed instead for monorepo pytest compatibility

### Removed

* `packages/contracts/tests/__init__.py` — Removed to fix pytest namespace collision across monorepo test dirs
* `packages/studio/tests/__init__.py` — Removed to fix pytest namespace collision
* `packages/runtime/tests/__init__.py` — Removed to fix pytest namespace collision
* `packages/verifier/tests/__init__.py` — Removed to fix pytest namespace collision

## Phase 2: Task Contract Studio

### Added

* `packages/studio/src/taskos_studio/intake.py` — Template-based task intake that accepts task_brief and task_type
* `packages/studio/src/taskos_studio/templates.py` — Contract templates registry with `@register_template` decorator
* `packages/studio/src/taskos_studio/normalize.py` — Contract normalization and JSON Schema validation
* `packages/studio/src/taskos_studio/renderers/__init__.py` — Renderer registry mapping backend names to render functions
* `packages/studio/src/taskos_studio/renderers/structured_llm.py` — OpenAI Structured Outputs renderer with strict mode constraints
* `packages/studio/src/taskos_studio/renderers/copilot_cli.py` — Copilot CLI instruction pack renderer with tool flags
* `packages/studio/src/taskos_studio/renderers/tool_mapper.py` — MCP-aware tool permission mapping and filtering
* `packages/studio/tests/conftest.py` — Studio test fixtures
* `packages/studio/tests/test_intake.py` — Intake module tests (6 tests)
* `packages/studio/tests/test_normalize.py` — Normalization tests (7 tests)
* `packages/studio/tests/test_renderers.py` — Renderer tests (15 tests)
* `packages/studio/tests/test_tool_mapper.py` — Tool mapper tests (16 tests)

### Modified

* `packages/studio/src/taskos_studio/__init__.py` — Updated with public re-exports

## Phase 3: Assurance Runtime

### Added

* `packages/runtime/src/taskos_runtime/state.py` — RuntimeState dataclass and FinalOutcome model
* `packages/runtime/src/taskos_runtime/controller.py` — Graph definition with `build_graph()` and `run_contract()` entry point
* `packages/runtime/src/taskos_runtime/executor.py` — Executor protocol and SeededMockExecutor
* `packages/runtime/src/taskos_runtime/persistence.py` — JSON checkpoint persistence with write-then-rename atomicity
* `packages/runtime/src/taskos_runtime/evidence.py` — Evidence pack assembly with SHA-256 digest-indexed manifest
* `packages/runtime/src/taskos_runtime/recourse.py` — Recourse strategy registry (retry/escalate)
* `packages/runtime/src/taskos_runtime/phases/__init__.py` — Phase node exports
* `packages/runtime/src/taskos_runtime/phases/policy_check.py` — PolicyCheckNode
* `packages/runtime/src/taskos_runtime/phases/approval.py` — ApprovalNode with side-effect manifest digest
* `packages/runtime/src/taskos_runtime/phases/execute.py` — ExecuteNode with executor protocol
* `packages/runtime/src/taskos_runtime/phases/validate.py` — ValidateNode running validator hooks
* `packages/runtime/src/taskos_runtime/phases/recourse.py` — RecourseNode with budget enforcement
* `packages/runtime/src/taskos_runtime/phases/evidence_pack.py` — EvidencePackNode for final assembly
* `packages/runtime/src/taskos_runtime/phases/failed.py` — FailedNode terminal state
* `packages/runtime/src/taskos_runtime/policy/__init__.py` — Policy module exports
* `packages/runtime/src/taskos_runtime/policy/engine.py` — PydanticPolicyEngine with register/evaluate
* `packages/runtime/src/taskos_runtime/policy/rules/__init__.py` — Policy rules registry
* `packages/runtime/src/taskos_runtime/policy/rules/github_actions.py` — Least-privilege permissions policy rule
* `packages/runtime/src/taskos_runtime/validators/__init__.py` — Validator exports
* `packages/runtime/src/taskos_runtime/validators/yaml_parse.py` — YAML parse validator
* `packages/runtime/src/taskos_runtime/validators/allowed_paths.py` — Allowed-paths-only validator
* `packages/runtime/src/taskos_runtime/validators/github_actions.py` — Explicit permissions validator
* `packages/runtime/src/taskos_runtime/validators/runner.py` — Validator runner executing all hooks
* `packages/runtime/tests/conftest.py` — Runtime test fixtures with demo contract and workflow constants
* `packages/runtime/tests/test_phases.py` — Phase transition and full pipeline tests (5 tests)
* `packages/runtime/tests/test_policy.py` — Policy engine and GitHub Actions rule tests (10 tests)
* `packages/runtime/tests/test_validators.py` — Validator tests (11 tests)
* `packages/runtime/tests/test_persistence.py` — Checkpoint persistence tests (7 tests)
* `packages/runtime/tests/test_recourse.py` — Recourse strategy tests (3 tests)
* `packages/runtime/tests/test_evidence.py` — Evidence assembly tests (6 tests)

### Modified

* `packages/runtime/src/taskos_runtime/__init__.py` — Updated with public re-exports

## Phase 4: Independent Verifier

### Added

* `packages/verifier/src/taskos_verifier/report.py` — VerificationReport and CheckResult models
* `packages/verifier/src/taskos_verifier/cli.py` — Click-based CLI with JSON/text output and --strict mode
* `packages/verifier/src/taskos_verifier/__main__.py` — CLI entry point
* `packages/verifier/src/taskos_verifier/checks/__init__.py` — Check module orchestration
* `packages/verifier/src/taskos_verifier/checks/schema.py` — Schema validation checks against canonical schemas
* `packages/verifier/src/taskos_verifier/checks/digest.py` — SHA-256 digest recomputation and integrity verification
* `packages/verifier/src/taskos_verifier/checks/referential.py` — Referential integrity checks (paths, IDs, versions)
* `packages/verifier/src/taskos_verifier/checks/replay.py` — Deterministic replay (schema validation, path-scope, policy skipped)
* `packages/verifier/tests/conftest.py` — Verifier test fixtures with good and bad evidence packs
* `packages/verifier/tests/test_schema_checks.py` — Schema check tests (5 tests)
* `packages/verifier/tests/test_digest_checks.py` — Digest check tests (3 tests)
* `packages/verifier/tests/test_referential_checks.py` — Referential integrity tests (4 tests)
* `packages/verifier/tests/test_replay_checks.py` — Replay check tests (5 tests)
* `packages/verifier/tests/test_cli.py` — CLI tests (6 tests)

### Modified

* `packages/verifier/pyproject.toml` — Added `[project.scripts]` entry point for `taskos-verify`

## Phase 5: End-to-End Integration and Demo

### Added

* `packages/runtime/src/taskos_runtime/pipeline.py` — End-to-end pipeline orchestrator (Studio → Runtime → Verifier)
* `packages/testkit/src/taskos_testkit/fixtures.py` — Shared test fixtures (contracts, seeded responses, auto-approve helpers)
* `packages/testkit/src/taskos_testkit/mock_executor.py` — SeededMockExecutor re-exports and helpers
* `tests/integration/conftest.py` — Integration test configuration with singleton reset and demo contract fixtures
* `tests/integration/test_full_pipeline.py` — Full pipeline integration tests (5 tests: recourse evidence, verification, single-attempt, instruction pack, attempt count)
* `tests/integration/test_evidence_snapshots.py` — Snapshot tests for evidence manifest structure with dynamic field normalization (2 tests)
* `tests/integration/__snapshots__/test_evidence_snapshots.ambr` — Syrupy snapshot baseline for manifest structure and artifact kinds
* `tests/integration/test_verifier_fixtures.py` — Verifier fixture tests with programmatically generated good and bad packs (7 tests: good pack, bad digest, bad schema, bad referential, verifier independence)
* `demo.py` — Interactive demo runner with `--auto-approve` flag for CI, narrates policy check, approval gate, validation, recourse, and verification

## Additional or Deviating Changes

* Step 5.4 specifies static fixture directories (`tests/fixtures/evidence-packs/good-pack/`, etc.) but the implementation generates packs dynamically in tests via the pipeline fixture and tampers with copies for bad-pack scenarios
  * Reason: Dynamically generated packs stay in sync with pipeline output and avoid stale fixture maintenance

## Release Summary

The first-slice framework implementation is now validation-complete.

Completed phases:
* Workspace foundation and shared schemas
* Task Contract Studio
* Assurance Runtime
* Independent Verifier
* End-to-end integration and demo
* Final validation

Validation status:
* `uv run pytest` passed across the full workspace
* `uv run ruff check .` passed
* `uv run ruff format --check .` passed
* `uv build packages/contracts` passed with packaged schemas included in the wheel

Follow-on implementation state is tracked separately in the remediation artifacts under `.copilot-tracking/2026-03-19/` for review-driven fixes and closeout.
