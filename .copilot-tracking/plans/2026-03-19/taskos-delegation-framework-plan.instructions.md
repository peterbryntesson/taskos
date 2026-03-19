---
applyTo: '.copilot-tracking/changes/2026-03-19/taskos-delegation-framework-changes.md'
---
<!-- markdownlint-disable-file -->
# Implementation Plan: taskos AI Delegation Framework — First Slice

## Overview

Implement a contract-first, risk-adaptive AI delegation framework as a Python-first `uv` workspace with five packages (shared schemas, Task Contract Studio, Assurance Runtime, Independent Verifier, and shared testkit), demonstrated through a deterministic GitHub Actions workflow-hardening scenario with policy checks, human approval, recourse, and digest-indexed evidence packs.

## Objectives

### User Requirements

* Define the collaboration boundary between Task Contract Studio and the Runtime — Source: ai-delegation-framework-research.md (Task Implementation Requests)
* Identify the shared schemas and interfaces both projects must align on from day one — Source: ai-delegation-framework-research.md (Task Implementation Requests)
* Select one end-to-end architecture that demonstrates governed delegation rather than prompt orchestration only — Source: ai-delegation-framework-research.md (Task Implementation Requests)
* Produce a working first vertical slice that proves the architecture in a greenfield repository — Source: ai-delegation-framework-research.md (Scope and Success Criteria)

### Derived Objectives

* Scaffold a Python-first `uv` workspace with five packages — Derived from: implementation-stack-research.md recommendation for Python-first workspace with shared schema package
* Implement `pydantic_graph` hybrid runtime with `PydanticAI Agent` for LLM invocation — Derived from: orchestration-alternatives-2026-research.md selection of pydantic_graph over LangGraph and custom controller
* Implement Python-native Pydantic policy engine behind `PolicyEngine` protocol — Derived from: policy-engine-alternatives-research.md elimination of OPA, Cedar, and Oso for slice 1
* Implement JSON file checkpoint persistence with write-then-rename atomicity — Derived from: persistence-testing-research.md selection of JSON over SQLite
* Implement MCP-aware tool permissions and backend target metadata in the contract schema — Derived from: agent-protocol-interop-research.md for future interoperability at low current cost
* Implement four-tier pytest test suite — Derived from: persistence-testing-research.md testing strategy definition
* Implement unsigned digest-indexed evidence packs with independent verification — Derived from: evidence-verifier-boundary-research.md boundary selection
* Demonstrate with deterministic GitHub Actions `permissions: write-all` → `contents: read` fixture — Derived from: demo-contract-fixture-research.md fixture selection
* Record approval against a pre-side-effect manifest digest and include shared-artifact version provenance in evidence manifests — Derived from: approval-gate-research.md and shared-architecture-research.md

## Context Summary

### Project Files

* The repository is greenfield — no source code, schemas, tests, or package manifests exist. Only research artifacts under `.copilot-tracking/research/` are present: repo-context-research.md

### References

* .copilot-tracking/research/2026-03-19/ai-delegation-framework-research.md — Primary research document with all resolved decisions
* .copilot-tracking/research/2026-03-19/open-source-packages-research.md — Guidance/Guardrails deferral decision
* .copilot-tracking/research/subagents/2026-03-19/shared-architecture-research.md — Ownership boundary and shared artifact definitions
* .copilot-tracking/research/subagents/2026-03-19/implementation-stack-research.md — Python-first stack selection
* .copilot-tracking/research/subagents/2026-03-19/orchestration-alternatives-2026-research.md — pydantic_graph hybrid selection
* .copilot-tracking/research/subagents/2026-03-19/policy-engine-alternatives-research.md — Python-native policy for slice 1, regorus for slice 2+
* .copilot-tracking/research/subagents/2026-03-19/persistence-testing-research.md — JSON persistence and four-tier testing
* .copilot-tracking/research/subagents/2026-03-19/demo-contract-fixture-research.md — Demo contract and fixture details
* .copilot-tracking/research/subagents/2026-03-19/evidence-verifier-boundary-research.md — Digest-indexed evidence and verifier scope
* .copilot-tracking/research/subagents/2026-03-19/agent-protocol-interop-research.md — MCP awareness, A2A deferral
* .copilot-tracking/research/subagents/2026-03-19/approval-gate-research.md — Single pre-side-effect approval gate
* .copilot-tracking/research/subagents/2026-03-19/task-contract-studio-research.md — Contract schema design and renderer targets
* .copilot-tracking/research/subagents/2026-03-19/delegation-theory-research.md — DeepMind delegation framing additions
* .copilot-tracking/research/subagents/2026-03-19/runtime-controller-choice-research.md — LangGraph rejection rationale

### Standards References

* JSON Schema draft 2020-12: https://json-schema.org/draft/2020-12/release-notes
* OpenAI Structured Outputs: https://developers.openai.com/api/docs/guides/structured-outputs
* MCP specification (2025-11-25): https://modelcontextprotocol.io/specification/2025-11-25
* OpenTelemetry Python: https://opentelemetry.io/docs/languages/python/
* W3C PROV overview: https://www.w3.org/TR/prov-overview/
* PydanticAI documentation: https://docs.pydantic.dev/latest/
* uv workspaces: https://docs.astral.sh/uv/concepts/projects/workspaces/

## Implementation Checklist

### [x] Implementation Phase 1: Workspace Foundation and Shared Schema Package

<!-- parallelizable: false -->

This phase establishes the repository scaffolding and the shared schema package that all other packages depend on. Must complete before any parallel work begins.

* [x] Step 1.1: Initialize uv workspace with five-package structure
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 15-82)
* [x] Step 1.2: Create JSON Schema family with MCP backend metadata and evidence provenance fields
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 83-194)
* [x] Step 1.3: Create Pydantic v2 model wrappers for all schemas
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 195-235)
* [x] Step 1.4: Create demo fixture files (seed and expected workflows)
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 236-295)
* [x] Step 1.5: Validate phase — run schema validation, Pydantic model tests, uv build
  * Run `uv sync` and `uv run pytest packages/contracts/tests/`

### [x] Implementation Phase 2: Task Contract Studio

<!-- parallelizable: true -->

Contract authoring, normalization, and backend rendering. Can run in parallel with Phase 3 and Phase 4 — different packages, different files, no shared state mutations.

* [x] Step 2.1: Implement plain-English task intake and contract drafting
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 308-333)
* [x] Step 2.2: Implement contract normalization and schema validation
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 334-355)
* [x] Step 2.3: Implement structured_llm backend renderer (strict JSON Schema output mode)
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 356-389)
* [x] Step 2.4: Implement copilot_cli backend renderer (prompt + tool allow/deny flags)
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 390-419)
* [x] Step 2.5: Implement MCP-aware tool permission mapping and backend discovery in renderers
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 420-449)
* [x] Step 2.6: Add unit tests for Studio components
  * Run `uv run pytest packages/studio/tests/`

### [x] Implementation Phase 3: Assurance Runtime

<!-- parallelizable: true -->

Runtime controller, policy engine, approval gate, execution step, evidence assembly, and recourse engine. Can run in parallel with Phase 2 and Phase 4 — different packages.

* [x] Step 3.1: Implement `pydantic_graph` phase machine with typed `BaseNode` subclasses
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 465-546)
* [x] Step 3.2: Implement `PolicyEngine` protocol and `PydanticPolicyEngine` for slice 1
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 547-590)
* [x] Step 3.3: Implement approval gate node with `pydantic_graph` pause/resume and side-effect manifest approval
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 591-623)
* [x] Step 3.4: Implement execution node with `PydanticAI Agent` and typed `output_type`
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 624-667)
* [x] Step 3.5: Implement JSON checkpoint persistence under `.taskos/runs/{run_id}/`
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 668-700)
* [x] Step 3.6: Implement validation nodes (YAML parse, allowed paths, permissions policy)
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 701-740)
* [x] Step 3.7: Implement recourse state machine (retry-with-repair and escalate-to-human)
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 741-776)
* [x] Step 3.8: Implement evidence pack assembly and manifest generation
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 777-827)
* [x] Step 3.9: Add unit tests for runtime components
  * Run `uv run pytest packages/runtime/tests/`

### [x] Implementation Phase 4: Independent Verifier

<!-- parallelizable: true -->

Standalone evidence verification CLI. Can run in parallel with Phase 2 and Phase 3 — different package, reads schemas from shared contracts package only.

* [x] Step 4.1: Implement verifier CLI skeleton with `click` or `argparse`
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 845-883)
* [x] Step 4.2: Implement schema validation checks against evidence manifest
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 884-906)
* [x] Step 4.3: Implement digest recomputation and integrity verification
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 907-929)
* [x] Step 4.4: Implement referential integrity checks (all referenced artifacts exist and link correctly)
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 930-952)
* [x] Step 4.5: Implement deterministic replay allowlist (schema validation, policy replay, path-scope checks)
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 953-979)
* [x] Step 4.6: Add unit tests for verifier components
  * Run `uv run pytest packages/verifier/tests/`

### [x] Implementation Phase 5: End-to-End Integration and Demo

<!-- parallelizable: false -->

Integrates all packages through the demo scenario. Must run after Phases 2, 3, and 4 complete because it exercises the full pipeline.

* [x] Step 5.1: Wire Studio → Runtime → Verifier end-to-end flow
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 996-1032)
* [x] Step 5.2: Implement integration tests with seeded mock executor
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 1033-1061)
* [x] Step 5.3: Implement snapshot tests for evidence manifest structure (syrupy)
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 1062-1085)
* [x] Step 5.4: Implement verifier fixture tests with known-good and known-bad packs
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 1086-1113)
* [x] Step 5.5: Create demo runner script for the workflow-hardening scenario
  * Details: .copilot-tracking/details/2026-03-19/taskos-delegation-framework-details.md (Lines 1114-1141)

### [x] Implementation Phase 6: Final Validation

<!-- parallelizable: false -->

* [x] Step 6.1: Run full project validation
  * Execute `uv run ruff check .` for linting
  * Execute `uv run ruff format --check .` for formatting
  * Execute `uv sync --all-packages` for build
  * Execute `uv run pytest` for full test suite
* [x] Step 6.2: Fix minor validation issues
  * Iterate on lint errors, formatting, and test failures
  * Apply fixes directly when corrections are straightforward
* [x] Step 6.3: Report blocking issues
  * Document issues requiring additional research
  * Provide next steps and recommended planning
  * Avoid large-scale fixes within this phase

## Planning Log

See [taskos-delegation-framework-log.md](.copilot-tracking/plans/logs/2026-03-19/taskos-delegation-framework-log.md) for discrepancy tracking, implementation paths considered, and suggested follow-on work.

## Dependencies

* Python 3.12+
* uv (workspace manager and package installer)
* pydantic >= 2.0 (typed models, schema generation)
* pydantic-ai (PydanticAI Agent for LLM invocation, pydantic_graph for state machine)
* jsonschema (JSON Schema draft 2020-12 validation)
* pyyaml (YAML parsing for GitHub Actions fixtures)
* ruff (linting and formatting)
* pytest + pytest-asyncio (test framework with async support)
* syrupy (snapshot testing)
* click (CLI for verifier)
* opentelemetry-api + opentelemetry-sdk (tracing)
* pydantic-logfire (OpenTelemetry integration with Pydantic)

## Success Criteria

* A plain-English engineering task can be turned into a canonical governed contract and rendered for two backends — Traces to: User Requirement (end-to-end architecture) + task-contract-studio-research.md
* Pre-execution policy check detects `permissions: write-all` and returns structured DENY with obligations — Traces to: policy-engine-alternatives-research.md
* Runtime pauses at approval gate, records human decision against a pre-side-effect manifest digest, and resumes — Traces to: approval-gate-research.md
* First execution attempt fails validation; recourse triggers repair-and-revalidate — Traces to: demo-contract-fixture-research.md
* Second attempt passes all validators with `contents: read` — Traces to: demo-contract-fixture-research.md
* Evidence pack is assembled with digests for all artifacts and explicit contract, renderer, runtime, validator, and policy bundle versions — Traces to: evidence-verifier-boundary-research.md + shared-architecture-research.md
* Independent verifier confirms pack integrity offline through schema, digest, referential, and deterministic replay checks — Traces to: evidence-verifier-boundary-research.md
* All four test tiers pass: unit, integration (seeded mock), snapshot, verifier fixtures — Traces to: persistence-testing-research.md
* Full lint and build passes with zero errors — Traces to: implementation-stack-research.md
