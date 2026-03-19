---
title: Implementation Stack Research
description: Research-backed recommendation for the first implementation stack and repository layout for the AI Delegation Framework
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: overview
keywords:
  - ai delegation
  - implementation stack
  - python
  - typescript
  - monorepo
estimated_reading_time: 10
---

## Research Scope

Primary document: `c:\Users\pbrynt\source\taskos\.copilot-tracking\research\2026-03-19\ai-delegation-framework-research.md`

Related local findings:

* [shared-architecture-research.md](./shared-architecture-research.md)
* [assurance-runtime-research.md](./assurance-runtime-research.md)
* [task-contract-studio-research.md](./task-contract-studio-research.md)
* [workspace-fit-research.md](./workspace-fit-research.md)
* [guidance-research.md](./guidance-research.md)
* [guardrails-research.md](./guardrails-research.md)

Research questions:

1. For a greenfield hackathon proving a contract-first authoring flow plus checkpointed assurance runtime, should the first slice be TypeScript-first, Python-first, or a mixed split?
2. What package and repository layout best preserves a shared schema package, studio, runtime, and independent verifier?
3. How do the available evidence from current research and upstream ecosystem maturity affect delivery speed, explainability, and risk?
4. What single stack should be selected for the first slice, and what alternatives should be explicitly rejected?

## Research Status

Status: Complete

## Executive Recommendation

Select a Python-first stack for the first slice.

Use one Python monorepo workspace with a language-neutral JSON Schema package at the center, and implement the first Studio, Runtime, and Verifier as separate Python packages that all depend on that shared schema package.

Do not use a mixed TypeScript and Python split for the first slice. Do not use a TypeScript-first stack for the first slice.

The practical reason is straightforward: the current research already converges on JSON Schema, OPA, OpenTelemetry, checkpointed runtime control, and Pydantic-style typed models. Python gives the fastest path to join those parts into one inspectable demo without spending the hackathon on cross-language glue.

## Evidence Summary

### Existing repo research already tilts toward Python for the runtime seam

The strongest local signals are not generic. They repeatedly assume a runtime architecture that maps more directly onto Python than TypeScript:

* The runtime recommendation explicitly calls for JSON Schema artifacts materialized into strongly typed models, OPA policy checks, OpenTelemetry traces, and Pydantic or equivalent validators: [assurance-runtime-research.md](./assurance-runtime-research.md)
* The contract authoring research uses Pydantic as the reference typed-model and schema-generation example for structured outputs and validators: [task-contract-studio-research.md](./task-contract-studio-research.md)
* The workspace-fit research concluded that Guidance and Guardrails are both Python-first and should not be adopted before the stack is chosen, which means a Python-first choice preserves optionality while a TypeScript-first choice pushes those tools further away: [workspace-fit-research.md](./workspace-fit-research.md)

This does not mean TypeScript is weak in absolute terms. It means the current design work has already selected runtime building blocks that are more coherent in Python.

### JSON Schema remains the source of truth regardless of language

JSON Schema draft 2020-12 remains the correct contract source of truth because it is language-neutral and explicitly supports bundling and embedded schemas, which matters for packaging contract, runtime-envelope, policy-result, validator-result, and evidence-manifest schemas together.

Relevant upstream evidence:

* The JSON Schema 2020-12 release notes describe compound schema documents and bundling guidance, which is useful for packaging a family of related delegation schemas without breaking `$ref` behavior: <https://json-schema.org/draft/2020-12/release-notes>
* The existing local contract research already selected JSON Schema draft 2020-12 as the strongest canonical contract format: [task-contract-studio-research.md](./task-contract-studio-research.md)

This matters for the stack choice because the language-specific packages should wrap and validate the schemas, not become the schema source of truth themselves.

### Python has the cleanest typed-model story for a contract-first runtime

Pydantic's current JSON Schema support is unusually strong for this use case:

* `BaseModel.model_json_schema()` and `TypeAdapter.json_schema()` generate JSON Schema directly
* Pydantic documents compliance with JSON Schema Draft 2020-12 and OpenAPI 3.1
* Pydantic supports model-level and field-level schema customization, top-level schema generation, and custom schema generation hooks

Source: <https://docs.pydantic.dev/latest/concepts/json_schema/>

That gives one coherent loop for the first slice:

1. Author canonical schemas as JSON Schema documents.
2. Load them in Python packages.
3. Bind them to Pydantic models where runtime typing helps.
4. Emit the same schemas back out for validators, structured outputs, and independent verification.

TypeScript can validate JSON Schema very well, but its strongest libraries split responsibilities:

* Ajv is excellent at validating JSON Schema Draft 2020-12 in JavaScript: <https://ajv.js.org/>
* Zod is excellent for TypeScript-first schemas and now supports JSON Schema conversion, but its center of gravity is still TypeScript-first schema authoring rather than JSON Schema as the primary canonical artifact: <https://zod.dev/>

For this project, the first slice is centered on a canonical contract and evidence family, not on frontend ergonomics. That makes Pydantic plus JSON Schema a better fit than Zod-first modeling.

### Checkpointed runtime support exists in both languages, but this does not justify a mixed stack

LangGraph now documents durable execution, interrupts, and human-in-the-loop support for both Python and JavaScript:

* Python overview: <https://docs.langchain.com/oss/python/langgraph/overview>
* JavaScript overview: <https://docs.langchain.com/oss/javascript/langgraph/overview>

Both docs present the same core benefits:

* Durable execution
* Human-in-the-loop interrupts
* Long-running stateful workflows
* Production-oriented deployment story

That is important because it removes the need to claim that JavaScript cannot do the runtime work. It can.

But it also means the deciding factor is not feature parity in orchestration. The deciding factor is which stack keeps the rest of the architecture simpler. Python wins because the typed-model, schema-generation, and optional AI-validation ecosystem already align with the rest of the research.

### OpenTelemetry and OPA do not force the language choice

Both stacks are viable for telemetry and policy:

* OpenTelemetry Python and OpenTelemetry JavaScript both report stable major components in their current language docs: <https://opentelemetry.io/docs/languages/python/> and <https://opentelemetry.io/docs/languages/js/>
* OPA is language-neutral and explicitly takes arbitrary structured JSON as input while returning arbitrary structured JSON decisions: <https://www.openpolicyagent.org/docs/latest/>

This means the real differentiator is not observability or policy support. It is how much glue code is needed to turn canonical schemas into runtime objects, validators, and independent verification tools.

### Copilot CLI favors a contract renderer, not a TypeScript stack choice

Copilot CLI matters to the first slice because the contract research uses it as a plausible execution backend. The official docs confirm:

* Programmatic execution via `copilot -p` or `gh copilot -p`
* Fine-grained allow and deny controls such as `--allow-tool='shell(git)'`, `--allow-tool='write'`, and `--deny-tool='shell(git push)'`
* Windows PowerShell support

Sources:

* <https://docs.github.com/en/copilot/concepts/agents/copilot-cli/about-copilot-cli>
* <https://cli.github.com/manual/gh_copilot>

That strengthens the contract-renderer architecture, but it does not favor TypeScript over Python. The CLI is an external execution target either way.

## Option Analysis

### Option 1: TypeScript-first

Definition:

* Shared schemas authored in JSON Schema and consumed from a pnpm workspace
* Studio, Runtime, and Verifier implemented in TypeScript
* Ajv used for schema validation and runtime envelope validation
* LangGraph JS or a custom state machine used for checkpointed execution

Strengths:

* Excellent monorepo tooling with pnpm workspaces and strict local package linking via `workspace:` dependencies: <https://pnpm.io/workspaces>
* Strong UI and developer-experience story if the Studio quickly becomes a browser product
* Ajv is mature, widely used, and Draft 2020-12 capable: <https://ajv.js.org/>
* Zod offers strong type ergonomics when the schema source of truth is TypeScript itself: <https://zod.dev/>

Weaknesses:

* It fights the current research center of gravity, which already assumes Pydantic-style typed models and Python-first optional packages
* It pushes the team to either author schemas twice or choose between Zod-first and JSON-Schema-first patterns early
* It makes later optional use of Guidance or Guardrails more awkward because both are Python-first: [guidance-research.md](./guidance-research.md) and [guardrails-research.md](./guardrails-research.md)

Delivery-speed assessment:

* Medium

Explainability assessment:

* High, if the team stays disciplined about JSON Schema as canonical source
* Medium, if the team drifts into Zod-first models and generated JSON Schema

Risk assessment:

* Medium

Why it should be rejected for the first slice:

* It is viable, but it requires replacing several already-selected examples and assumptions from the current research rather than directly implementing them.

### Option 2: Python-first

Definition:

* Shared schemas authored as JSON Schema documents in a dedicated package
* Studio, Runtime, and Verifier implemented as separate Python packages in one workspace
* Pydantic used for typed runtime models and schema-bound validation helpers
* OPA used as a sidecar CLI or service for policy decisions
* OpenTelemetry used for step and attempt tracing
* LangGraph Python or an explicit checkpointed state machine used for pause and resume control

Strengths:

* Best alignment with current research recommendations for runtime typing, schema generation, and validator shape
* Clean path from schema package to runtime models to verifier without cross-language code generation in the first slice
* Preserves later optionality for Guidance or Guardrails without committing to them now: [workspace-fit-research.md](./workspace-fit-research.md)
* uv workspaces natively support multi-package Python repositories with applications and libraries sharing one lockfile and editable workspace dependencies: <https://docs.astral.sh/uv/concepts/projects/workspaces/>

Weaknesses:

* Browser-first Studio UX is less natural if the first slice must ship as a polished web app immediately
* TypeScript consumers later will still need generated bindings or raw-schema consumption

Delivery-speed assessment:

* High

Explainability assessment:

* High

Risk assessment:

* Low

Why it should be selected:

* It is the shortest path from the current research corpus to a working demo that proves contract authoring, governed runtime execution, validation, recourse, and independent verification.

### Option 3: Mixed split

Definition:

* Studio in TypeScript
* Runtime and Verifier in Python
* Shared schema package bridged across both ecosystems from day one

Strengths:

* Each side gets its most natural language, at least in theory
* A future product split might eventually look like this if the Studio becomes a serious web application while the Runtime remains a Python service

Weaknesses:

* Two package managers, two lockfiles, two test runners, two type systems, and immediate schema-binding drift risk
* Harder debugging because contract bugs can originate in schema authoring, generated bindings, renderer output, runtime model binding, or verifier input normalization
* Slower demo iteration because every change to the contract seam must be proven in two ecosystems before the team can trust it

Delivery-speed assessment:

* Low

Explainability assessment:

* Medium

Risk assessment:

* High

Why it should be rejected for the first slice:

* The first slice is trying to prove a seam. A mixed stack introduces seam complexity before the seam is stable.

## Delivery-Speed, Explainability, and Risk Comparison

| Option | Delivery speed | Explainability | Risk | Summary |
| --- | --- | --- | --- | --- |
| TypeScript-first | Medium | Medium to High | Medium | Strong platform choice if the Studio becomes a UI-heavy product quickly, but it adds more translation work around the current runtime assumptions |
| Python-first | High | High | Low | Best fit for the researched architecture and fastest path to a coherent hackathon slice |
| Mixed split | Low | Medium | High | Best reserved for a later phase after the contract seam is stable and versioned |

## Recommended Repository Layout

The best first-slice layout is a single Python workspace with one language-neutral schema package and separate packages for authoring, execution, and independent verification.

Recommended shape:

```text
taskos/
├── pyproject.toml
├── uv.lock
├── README.md
├── packages/
│   ├── delegation_schemas/
│   │   ├── pyproject.toml
│   │   ├── schemas/
│   │   │   ├── task-contract.schema.json
│   │   │   ├── runtime-envelope.schema.json
│   │   │   ├── policy-decision.schema.json
│   │   │   ├── validator-result.schema.json
│   │   │   ├── recourse-event.schema.json
│   │   │   └── evidence-manifest.schema.json
│   │   └── src/delegation_schemas/
│   │       ├── registry.py
│   │       ├── digests.py
│   │       └── loaders.py
│   ├── contract_studio/
│   │   ├── pyproject.toml
│   │   └── src/contract_studio/
│   │       ├── authoring_flow.py
│   │       ├── normalization.py
│   │       ├── renderers/
│   │       └── cli.py
│   ├── assurance_runtime/
│   │   ├── pyproject.toml
│   │   └── src/assurance_runtime/
│   │       ├── controller.py
│   │       ├── checkpoints.py
│   │       ├── policy/
│   │       ├── validators/
│   │       ├── evidence/
│   │       └── cli.py
│   ├── independent_verifier/
│   │   ├── pyproject.toml
│   │   └── src/independent_verifier/
│   │       ├── verify_manifest.py
│   │       ├── verify_contract.py
│   │       └── cli.py
│   └── shared_testkit/
│       ├── pyproject.toml
│       └── src/shared_testkit/
├── policy/
│   ├── pre_execution.rego
│   └── post_execution.rego
├── examples/
│   ├── demo-task/
│   └── failing-run/
└── tests/
```

### Why this layout is strongest

* `delegation_schemas` is the only package allowed to define canonical schema files and schema version registry rules
* `contract_studio` depends on `delegation_schemas` but not on `assurance_runtime`
* `assurance_runtime` depends on `delegation_schemas` but not on `contract_studio`
* `independent_verifier` depends only on `delegation_schemas` plus its own verification helpers, which preserves independence from runtime internals
* `policy/` sits outside the runtime package so policy artifacts remain reviewable and testable as first-class files

### Boundary rules that matter

The repo layout only works if these dependency rules are enforced:

* Studio may publish contracts, but may not import runtime controller internals
* Runtime may execute contracts, but may not mutate canonical schemas
* Verifier may inspect contracts and evidence, but may not depend on runtime-only helper modules that could hide evidence interpretation logic
* Shared test fixtures should live in `shared_testkit`, not inside runtime or studio, so golden demo cases are reusable across all three packages

## Recommended First-Slice Implementation Stack

Recommended stack:

* Package manager and workspace: `uv`
* Language: Python 3.12+
* Canonical schema source: JSON Schema Draft 2020-12 files
* Typed model layer: Pydantic v2
* Policy engine: OPA via CLI or local sidecar server
* Telemetry: OpenTelemetry Python
* Checkpointed orchestration: LangGraph Python or a small explicit state machine with persisted checkpoints
* Studio interface for first slice: CLI or lightweight local app, not a full web frontend requirement
* Runtime interface for first slice: CLI that consumes a published contract plus input artifacts
* Verifier interface for first slice: standalone CLI that validates contract plus evidence manifest independently of runtime success reporting

### Why the Studio should stay lightweight in slice one

The first slice is about proving that a plain-English task becomes a governed contract and then a checkpointed execution with evidence. A web-heavy Studio would shift effort into UI composition before the core seam is proven.

A CLI or minimal local app is enough to prove:

* contract drafting
* normalization
* backend rendering
* contract publication
* preview of scope, permissions, validation, and evidence expectations

If the seam proves out, a TypeScript Studio can be added later as a consumer of the same schema package.

## Explicit Rejections

### Reject: Mixed TypeScript Studio plus Python Runtime for the first slice

Reason:

* It optimizes for eventual product shape instead of hackathon proof speed.
* It introduces versioning, generation, and debugging complexity before the contract seam is stable.

### Reject: TypeScript-first for the first slice

Reason:

* It is viable, but it does not fit the current research as directly as Python-first.
* It would force the team to re-decide typed-model and validation conventions that the current research already treated concretely.

### Do not reject forever: TypeScript Studio as a second-phase addition

Reason:

* Once the schema package is stable and the runtime evidence model is proven, a TypeScript UI can be added safely as a consumer rather than as a co-owner of the canonical seam.

## Final Decision

For the first slice of the AI Delegation Framework, choose a Python-first monorepo built with uv workspaces, centered on a language-neutral JSON Schema package and separate Python packages for Studio, Runtime, and Independent Verifier.

That choice best satisfies the hackathon criteria because it maximizes delivery speed, keeps the control plane explainable, minimizes seam risk, and preserves a clean upgrade path to a later TypeScript Studio once the contract boundary is stable.

## Recommended Next Research

* Define the exact first demo task and failure mode so the schema family can be scoped to one vertical slice
* Decide whether the checkpoint engine should be LangGraph Python or a smaller custom state machine for the demo
* Define how schema publication and digest pinning should work between Studio and Runtime
* Determine whether the verifier should validate only manifest integrity and schema conformance, or also replay selected policy and validator checks

## Clarifying Questions

* Does the first slice need a browser-based Studio, or is a CLI-driven authoring flow acceptable for the hackathon demo?
* Does the team want the verifier to remain a local CLI only, or should it also support offline artifact bundles that can be handed to a reviewer?
* Is there any requirement that the first slice integrate with an existing JavaScript UI stack outside this repository?