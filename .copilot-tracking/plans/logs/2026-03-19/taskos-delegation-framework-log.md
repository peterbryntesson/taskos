<!-- markdownlint-disable-file -->
# Planning Log: taskos AI Delegation Framework — First Slice

## Discrepancy Log

Gaps and differences identified between research findings and the implementation plan.

### Unaddressed Research Items

* DR-02: OpenTelemetry tracing integration depth is underspecified
  * Source: ai-delegation-framework-research.md (Lines 350-360) — Runtime should use OpenTelemetry for step-level evidence
  * Reason: Pydantic Logfire integration provides automatic span creation for pydantic_graph node transitions and PydanticAI Agent calls, but the exact span attributes, trace export format, and trace bundling for the evidence pack are not detailed in the plan.
  * Impact: medium — Tracing works at a basic level via Logfire integration, but the evidence pack's `trace/` directory content and format need refinement during implementation

* DR-03: Copilot CLI backend is rendered but not executed in the first slice
  * Source: task-contract-studio-research.md (Lines 85-100) — Copilot CLI programmatic execution surface
  * Reason: The first slice uses a seeded mock executor for determinism. Real Copilot CLI execution would require live tool invocation, authentication, and nondeterministic results that conflict with the demo's deterministic design.
  * Impact: low — Renderer exists and produces valid instruction packs; live execution is a natural follow-on

* DR-04: Contract intake is template-based, not LLM-assisted
  * Source: task-contract-studio-research.md — Studio should turn plain-English tasks into contracts
  * Reason: LLM-assisted contract drafting adds significant complexity (prompt engineering, output validation, model dependency) without strengthening the governance narrative for the first slice.
  * Impact: low — Template-based intake proves the architecture; LLM-assisted authoring is a natural follow-on

* DR-05: Delegation theory task characteristics are included in schema but not actively used in policy evaluation
  * Source: delegation-theory-research.md (Lines 31-50) — Task characteristics should inform risk-adaptive trust calibration
  * Reason: The first slice has one fixed policy check. Risk-adaptive policy routing based on criticality, uncertainty, and verifiability requires multiple policies and a dispatcher, which is slice 2+ scope.
  * Impact: low — Schema carries the fields; active policy routing is follow-on work

* DR-06: Pydantic_graph beta APIs (Steps, Joins, Parallel Execution) not evaluated for use
  * Source: orchestration-alternatives-2026-research.md (Potential Next Research) — Beta APIs could simplify multi-check validation
  * Reason: The first slice has a linear phase topology with one branch point (validate → recourse or evidence). Beta APIs add risk and API instability for no immediate benefit.
  * Impact: low — Can be evaluated for future slices with parallel validation or multi-check gates

* DR-07: regorus Python wheel building strategy not resolved
  * Source: policy-engine-alternatives-research.md (Lines 130-140) — Python wheels must be built from source
  * Reason: regorus is explicitly deferred to slice 2+ and wheel building is an operational task, not a first-slice implementation concern
  * Impact: low — Affects slice 2+ only; PolicyEngine protocol interface allows clean swap

* DR-08: OpenTelemetry trace evidence bundle structure remains intentionally deferred beyond the initial version fields
  * Source: ai-delegation-framework-research.md (Lines 350-360) — Runtime should use OpenTelemetry for step-level evidence
  * Reason: The plan now captures artifact version provenance and evidence-pack structure, but still defers the exact span attribute taxonomy and export bundle layout
  * Impact: low — Does not block the first-slice control flow or verifier boundary

### Plan Deviations from Research

* DD-01: Using `FileStatePersistence` from pydantic_graph instead of fully custom persistence
  * Research recommends: Custom persistence module with `save_checkpoint`, `load_latest`, `append_event`, `list_history` interface under `.taskos/runs/{run_id}/` — persistence-testing-research.md
  * Plan implements: `pydantic_graph` `FileStatePersistence` for graph state, supplemented by custom event writing for domain artifacts (policy results, approvals, validators, recourse)
  * Rationale: `FileStatePersistence` handles graph state serialization, pause/resume, and checkpoint writing. Custom code only needed for domain events, evidence artifacts, and the `meta.json` commit marker. This reduces implementation surface while preserving the checkpoint directory layout.

* DD-02: Evidence pack assembled as a directory, not a zip bundle
  * Research recommends: "a small directory or zip bundle" — evidence-verifier-boundary-research.md
  * Plan implements: Directory only for the first slice
  * Rationale: Directory is simpler to inspect during demos and development. Zip bundling is a trivial follow-on (one `shutil.make_archive` call) that adds no architectural value in the first slice.

* DD-03: W3C PROV vocabulary used as structural inspiration, not formal compliance
  * Research recommends: PROV-inspired evidence manifest — ai-delegation-framework-research.md
  * Plan implements: Custom manifest with provenance-like fields (activity_id, agents, attestation_chain) but no formal PROV-N or PROV-JSON serialization
  * Rationale: Formal PROV serialization adds a vocabulary and tooling dependency without strengthening the first-slice demo. The manifest carries the same conceptual structure (entities, activities, agents) without requiring PROV parser infrastructure.

## Implementation Paths Considered

### Selected: Python-first uv workspace with pydantic_graph hybrid runtime

* Approach: Single Python monorepo workspace using uv, five packages (contracts, studio, runtime, verifier, testkit), pydantic_graph as typed state machine backbone, PydanticAI Agent for LLM invocation, Python-native Pydantic policy engine, JSON checkpoint persistence, JSON Schema draft 2020-12 for all canonical schemas
* Rationale: Best alignment with all resolved research decisions. Python-first keeps the schema, typed-model, policy, runtime, and verifier ecosystems in one language with zero cross-language glue. `pydantic_graph` provides persistence, pause/resume, type-checked transitions, and visualization with same code readability as a custom controller.
* Evidence: implementation-stack-research.md, orchestration-alternatives-2026-research.md, policy-engine-alternatives-research.md, persistence-testing-research.md

### IP-01: TypeScript-first pnpm workspace

* Approach: TypeScript monorepo with pnpm workspaces, Ajv for schema validation, LangGraph JS for checkpointed runtime
* Trade-offs: Strong frontend story and monorepo tooling, but fights the research center of gravity. All runtime architecture examples use Python-native patterns. Cross-language schemas require choosing between Zod-first and JSON-Schema-first patterns. Pushes Guidance/Guardrails further away.
* Rejection rationale: Research convergence on Python-native runtime building blocks makes TypeScript-first a friction choice for the first slice. Evidence: implementation-stack-research.md

### IP-02: LangGraph Python for runtime controller

* Approach: Use LangGraph Python as the runtime controller instead of pydantic_graph
* Trade-offs: Stronger long-term feature set (concurrent branches, nested subgraphs, commercial deployment platform), but graph-native execution model and node re-execution semantics reduce demo transparency. Heavier framework commitment.
* Rejection rationale: First slice is a mostly-linear governed execution flow. pydantic_graph nodes are plain dataclasses with `run()` methods — better demo explainability. Evidence: runtime-controller-choice-research.md, orchestration-alternatives-2026-research.md

### IP-03: Pure custom Python phase machine (no framework)

* Approach: Hand-built state machine with custom persistence, transitions, and checkpoint management
* Trade-offs: Maximum control and transparency, but requires building persistence, pause/resume, typed state management, transition logic, and visualization from scratch.
* Rejection rationale: pydantic_graph provides all of these with the same level of code readability. Evidence: orchestration-alternatives-2026-research.md

### IP-04: OPA for first-slice policy engine

* Approach: Run OPA server or embedded OPA for policy evaluation from the start
* Trade-offs: Full Rego language with declarative policy separation, structured decisions, and ecosystem tooling. But requires learning Rego, binary dependency, and operational overhead for one YAML key-value policy check.
* Rejection rationale: One policy check on a YAML key does not justify an external policy engine. Python-native PolicyResult is a better evidence artifact. PolicyEngine protocol preserves clean upgrade path. Evidence: policy-engine-alternatives-research.md

### IP-05: Burr (Apache Incubating) as runtime controller

* Approach: Use Burr as the state machine framework instead of pydantic_graph
* Trade-offs: Zero-dependency core, built-in telemetry UI, pluggable persistence. Strong candidate. But less natural Pydantic v2 fit, smaller community (1.9k vs 15.6k stars).
* Rejection rationale: pydantic_graph has more natural Pydantic v2 alignment and a larger community. Burr is a credible fallback if pydantic_graph proves unsuitable. Evidence: orchestration-alternatives-2026-research.md

## Suggested Follow-On Work

Items identified during planning that fall outside current scope.

* WI-01: LLM-Assisted Contract Authoring — Replace template-based intake with PydanticAI Agent-powered contract drafting from plain English (medium priority)
  * Source: DR-04, task-contract-studio-research.md
  * Dependency: Phase 2 completion (Studio package exists with template-based intake)

* WI-02: Live Copilot CLI Execution Backend — Execute rendered Copilot CLI instruction packs against real `copilot -p` invocations (medium priority)
  * Source: DR-03, task-contract-studio-research.md
  * Dependency: Phase 2 completion (CLI renderer exists)

* WI-03: regorus Policy Engine Integration — Implement `RegorusPolicyEngine` behind the `PolicyEngine` protocol for declarative Rego policies (medium priority)
  * Source: DR-07, policy-engine-alternatives-research.md
  * Dependency: Phase 3 completion (PolicyEngine protocol exists), regorus Python wheel availability

* WI-04: Risk-Adaptive Policy Routing — Use `task_characteristics` to dispatch to different policy rulesets based on criticality, uncertainty, and verifiability (low priority)
  * Source: DR-05, delegation-theory-research.md
  * Dependency: WI-03 completion (need multiple policies to route between)

* WI-05: Signed Evidence Provenance — Add DSSE or in-toto signed envelope to evidence manifests with real key management (low priority)
  * Source: evidence-verifier-boundary-research.md
  * Dependency: Phase 4 completion (verifier exists with digest checks)

* WI-06: A2A Protocol Integration — Implement A2A AgentCard generation and task lifecycle mapping for cross-agent delegation (low priority)
  * Source: agent-protocol-interop-research.md
  * Dependency: Phase 5 completion (end-to-end pipeline works)

* WI-07: OpenTelemetry Trace Evidence Bundling — Define exact span attributes, trace export format, and trace bundling conventions for the evidence pack (medium priority)
  * Source: DR-02, ai-delegation-framework-research.md
  * Dependency: Phase 3 completion (runtime with Logfire integration)

* WI-08: Zip Evidence Pack Bundling — Add `--zip` option to evidence pack assembly for portable pack distribution (low priority)
  * Source: DD-02, evidence-verifier-boundary-research.md
  * Dependency: Phase 3 completion (evidence assembly exists)

* WI-09: pydantic_graph Beta API Evaluation — Evaluate Steps, Joins, and Parallel Execution APIs for multi-check validation gates (low priority)
  * Source: DR-06, orchestration-alternatives-2026-research.md
  * Dependency: Phase 5 completion (baseline runtime working)

* WI-10: Runtime-Level MCP Session Reuse — Extend renderer-level MCP tool discovery into reusable runtime sessions and dynamic server registration (medium priority)
  * Source: agent-protocol-interop-research.md
  * Dependency: Phase 2 completion (renderer-level MCP discovery and filtering exists)
