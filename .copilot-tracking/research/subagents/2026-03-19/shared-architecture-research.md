---
title: Shared Architecture Research
description: Research findings on the collaboration boundary and end-to-end architecture joining Task Contract Studio with the Assurance, Evidence, and Recourse Runtime
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: overview
keywords:
  - ai delegation
  - task contract studio
  - assurance runtime
  - evidence pack
  - architecture
estimated_reading_time: 11
---

## Research Scope

Primary document: `c:\Users\pbrynt\source\taskos\.copilot-tracking\research\2026-03-19\ai-delegation-framework-research.md`

Research focus: the collaboration boundary and end-to-end architecture joining Task Contract Studio with the Assurance, Evidence, and Recourse Runtime.

Research questions:

1. What is the cleanest division of ownership between the two hackathon projects?
2. What shared artifacts and versioned interfaces must both projects align on from day one?
3. What end-to-end control flow best demonstrates that a plain-English task becomes a governed contract, then a validated execution with evidence and recourse?
4. What implementation slice is most credible for a hackathon demo, given the repository is greenfield?
5. Which alternatives for project split and integration are weaker, and why?

## Research Status

Status: Complete

## Inputs Used

Local research inputs:

* [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)
* [task-contract-studio-research.md](./task-contract-studio-research.md)
* [assurance-runtime-research.md](./assurance-runtime-research.md)
* [repo-context-research.md](./repo-context-research.md)

External references:

* Open Policy Agent overview: <https://www.openpolicyagent.org/docs/latest/>
* OpenTelemetry traces concept docs: <https://opentelemetry.io/docs/concepts/signals/traces/>
* W3C PROV overview: <https://www.w3.org/TR/prov-overview/>
* GitHub Copilot CLI concept docs: <https://docs.github.com/en/copilot/concepts/agents/copilot-cli/about-copilot-cli>

## Executive Recommendation

The cleanest split is this:

* Task Contract Studio owns authoring, normalization, schema-backed editing, backend rendering, and contract publication.
* Assurance, Evidence, and Recourse Runtime owns policy evaluation, execution orchestration, validator execution, evidence capture, recourse, approvals, and final decisioning.

The seam between them is not a prompt and not an internal object model. The seam should be a versioned contract package with a small family of shared JSON artifacts.

This is the decisive recommendation for a greenfield hackathon because it preserves a strong product identity for each project while still forcing both teams to align on the one thing that matters most: a governed contract envelope that survives authoring, execution, validation, and audit.

## Key Discoveries

### 1. The right project split is authoring versus governance, not planning versus execution

A weaker split would let both projects mutate the contract or both projects define validation semantics. That creates duplicated authority and ambiguous ownership.

The stronger split is:

* Studio answers: what work is being delegated, under what explicit boundaries, and in which backend-specific form.
* Runtime answers: may this contract run, what happened during execution, does the result satisfy policy and validators, and what happens when it does not.

This mirrors the strongest findings from the parallel research streams:

* The contract research concluded that the canonical artifact must carry scope, permissions, validation, recourse, evidence, and execution topology rather than acting as a prompt wrapper.
* The runtime research concluded that policy decisions, control flow, evidence, and recourse should remain explicit structured outputs rather than implicit runtime behavior.

### 2. Both projects must share a contract package, not separate ad hoc schemas

The two projects need shared artifacts from day one because almost every important question crosses the seam:

* Which tools are allowed?
* Which outputs are required?
* Which checks must run?
* Which evidence artifacts are mandatory?
* Which recourse actions are permitted?

If each project invents these independently, the demo becomes a brittle integration between two moving targets.

### 3. The best demo flow is a visible control loop with one intentional failure and one recourse path

The most persuasive hackathon narrative is not silent success. It is a governed cycle that the audience can inspect:

1. A plain-English engineering task enters Task Contract Studio.
2. Studio produces a closed, versioned task contract with output schema, permission boundary, validation rules, and evidence requirements.
3. Runtime performs pre-execution policy checks.
4. Runtime executes against a bounded backend.
5. Runtime captures trace and step evidence.
6. Runtime validates the candidate result.
7. Runtime triggers one recourse path after a deliberate validation failure.
8. Runtime emits a final evidence pack and outcome.

This uses the runtime findings well because OPA can return structured policy decisions, OpenTelemetry gives a correlated step trace, and PROV provides a principled vocabulary for evidence and derivation.

### 4. The most credible hackathon slice is one vertical path, two backend renderers, and one runtime controller

The repository is effectively empty, so the winning move is not a platform build. It is a narrow vertical slice with enough realism to prove the architecture:

* One contract schema package.
* One Studio authoring path from plain English to canonical contract.
* Two backend renderers, for example strict structured LLM payload and Copilot CLI instruction pack.
* One Runtime controller that runs pre-check, execution, validation, recourse, and evidence pack build.
* One demo task with a predictable validator failure and human-readable evidence output.

Anything broader than that risks spending the hackathon on scaffolding rather than proof.

## Recommended Ownership Boundary

### Task Contract Studio owns

* Plain-English task intake.
* Contract drafting and normalization.
* Canonical contract schema authoring and version upgrades.
* Backend renderers that compile the canonical contract into executor-specific instruction packs.
* Authoring-time contract linting and completeness checks.
* Contract publication as immutable versioned artifacts.
* Contract preview UX or CLI that shows scope, tools, validations, and evidence expectations before execution.

### Assurance, Evidence, and Recourse Runtime owns

* Runtime request envelope creation for a specific contract version and input set.
* Pre-execution policy decisions.
* Human approval gates when risk, side effects, or policy require them.
* Executor invocation.
* In-flight tracing and step journal capture.
* Output validators and post-execution policy checks.
* Recourse orchestration.
* Evidence pack assembly, manifest generation, and final outcome decision.

### Shared and jointly governed

These artifacts need explicit shared ownership even if one repo publishes them first:

* Canonical task contract schema.
* Contract renderer compatibility rules.
* Runtime request envelope schema.
* Validator result schema.
* Policy decision schema.
* Evidence manifest schema.
* Recourse event schema.
* Status enums and error codes.
* Versioning and compatibility policy.

The practical rule is simple: Studio may create or update contract artifacts, but Runtime is the source of truth for whether those artifacts are executable under policy and how execution outcomes are interpreted.

## Shared Artifacts And Interfaces

Both projects should align on the following package boundary from day one.

### 1. Canonical task contract

Purpose:

* Describes delegated intent, boundaries, expected outputs, validations, recourse policy, evidence requirements, and execution hints.

Owned primarily by:

* Task Contract Studio.

Used by:

* Runtime policy engine.
* Runtime controller.
* Backend renderers.
* Evidence builder.

Minimum required sections:

* `contract_version`
* `contract_id`
* `title`
* `intent`
* `inputs`
* `outputs`
* `scope`
* `permissions`
* `validation`
* `recourse`
* `evidence`
* `budget`
* `execution`
* `metadata`

### 2. Runtime request envelope

Purpose:

* Binds a published contract version to a specific execution attempt, input artifact set, environment, and operator context.

Owned primarily by:

* Runtime.

Used by:

* Policy engine.
* Controller.
* Trace root span creation.
* Evidence pack manifest.

Suggested fields:

* `request_id`
* `contract_ref`
* `input_artifacts`
* `requested_backend`
* `risk_posture`
* `operator`
* `created_at`

### 3. Policy decision result

Purpose:

* Carries structured allow, deny, and obligation outcomes from pre-run or post-run checks.

Why it matters:

* OPA is strongest when it returns structured JSON decisions rather than only booleans. That allows the runtime to enforce not only allow or deny, but also obligations such as requiring approval or requiring extra evidence.

Suggested fields:

* `decision_id`
* `phase`
* `allowed`
* `violations`
* `obligations`
* `policy_version`

### 4. Validator result

Purpose:

* Normalized shape for schema, semantic, and policy-adjacent validators.

Suggested fields:

* `validator_id`
* `validator_type`
* `status`
* `findings`
* `input_digest`
* `output_digest`
* `executed_at`

### 5. Evidence manifest

Purpose:

* The final auditable index of what happened, by whom, under which contract, with which outputs and checks.

Why it matters:

* PROV is useful here because it frames evidence in terms of entities, activities, and agents involved in producing an outcome, which is exactly the trust question the demo must answer.

Suggested sections:

* `manifest_version`
* `request_id`
* `contract_ref`
* `attempts`
* `artifacts`
* `traces`
* `policy_decisions`
* `validator_results`
* `approvals`
* `recourse_history`
* `final_outcome`

### 6. Recourse event

Purpose:

* Makes every retry, repair, escalation, or abort explicit and auditable.

Suggested fields:

* `event_id`
* `trigger`
* `strategy`
* `attempt_number`
* `prior_result_ref`
* `decision_reason`
* `approved_by`
* `timestamp`

### 7. Versioning policy

Both projects should agree on these rules immediately:

* Every shared artifact schema has an explicit semantic version.
* Runtime must reject unsupported major contract versions.
* Studio must render backend packs only from canonical contracts that pass schema validation.
* Evidence manifests must include the exact contract version, renderer version, runtime version, validator versions, and policy bundle version.

## Recommended End-To-End Control Flow

### Sample demo task

Plain-English task:

* Update a repository CI workflow so pull requests run lint and unit tests and return a concise change summary.

This task is strong for the demo because it is concrete, bounded, and easy to validate, but it still exercises file edits, shell tools, output structure, and approval boundaries.

### Flow

1. A user enters the plain-English task into Task Contract Studio.
2. Studio extracts objective, definition of done, in-bounds files, out-of-bounds files, allowed tools, denied tools, result schema, validator requirements, recourse policy, and evidence requirements.
3. Studio emits canonical contract `task-contract.v1.json` and shows a human-readable review summary.
4. Studio renders an execution pack for the selected backend, such as Copilot CLI with explicit `--allow-tool` and `--deny-tool` equivalents or a strict structured-output prompt.
5. Runtime receives the published contract plus a runtime request envelope.
6. Runtime runs a pre-execution OPA policy check against contract, backend, side effects, and risk posture.
7. If the policy returns obligations, Runtime pauses for approval before side-effecting execution.
8. Runtime starts an execution attempt and creates a root trace with child spans for preparation, execution, validation, and evidence packing.
9. Runtime invokes the bounded executor.
10. Runtime records step journal entries, tool invocations, timestamps, and output digests.
11. Runtime runs schema validation and one semantic validator.
12. A deliberate failure is injected or naturally produced, such as the result omitting required evidence or modifying an out-of-bounds file.
13. Runtime records validator findings and asks the recourse engine for the next action.
14. Runtime performs one recourse path, preferably `retry_with_tighter_constraints` or `repair_and_revalidate`.
15. Runtime reruns the necessary stage, then revalidates.
16. Runtime assembles the evidence manifest with links or digests for contract, trace, validator results, policy decisions, approvals, and final output.
17. Runtime returns a final outcome of `completed`, `escalated`, or `failed_with_evidence`.

### Why this flow is the strongest demo

* It shows the full boundary between authoring and runtime governance.
* It proves the contract is not decorative because policy, validator, and evidence steps all depend on it.
* It demonstrates trust through inspectable artifacts rather than claims.
* It keeps the failure and recourse narrative understandable to an audience in a short demo.

## Demo-Grade Implementation Slice

### Recommended slice

Build only this first:

* A small Studio CLI or minimal web form that converts a plain-English task into a canonical JSON contract.
* A shared `schemas` package containing the contract, runtime request, validator result, recourse event, and evidence manifest schemas.
* A backend renderer package with two targets:
  * strict structured-output LLM payload.
  * Copilot CLI instruction pack with bounded tool permissions.
* A Runtime controller CLI or service that:
  * loads contract plus request envelope,
  * runs pre-execution policy,
  * executes one backend,
  * captures trace and step journal,
  * runs two validators,
  * applies one recourse strategy,
  * emits an evidence pack.

### Why this slice is credible

* It matches the greenfield reality documented in [repo-context-research.md](./repo-context-research.md).
* It creates durable assets that can outlive the hackathon, especially the shared schema package.
* It proves two executor backends without requiring two full runtime implementations.
* It keeps the number of moving parts small enough to finish.

## Weaker Alternatives

### Alternative 1: Split by frontend versus backend

Why it is weaker:

* It sounds operationally convenient but says nothing about product ownership.
* It would force both teams to share domain logic around contracts, validation, and evidence.
* The boundary would be technical plumbing rather than architectural meaning.

### Alternative 2: Let Studio own contract plus validation, and Runtime own only execution

Why it is weaker:

* Validation rules may originate in the contract, but runtime validation results are operational facts and belong with execution governance.
* This split would make Runtime a thin shell around an executor instead of a trust layer.
* Evidence and recourse become awkward because their triggers depend on runtime validator outcomes.

### Alternative 3: Let Runtime rewrite contracts in-flight

Why it is weaker:

* It destroys auditability because the contract is no longer the stable plan against which execution is judged.
* It makes evidence ambiguous because the audience cannot tell whether failure came from execution or contract mutation.
* It encourages hidden behavior rather than explicit recourse.

### Alternative 4: Maintain separate schemas in each project with adapters later

Why it is weaker:

* It feels faster at the start and becomes slower almost immediately.
* Adapter code would dominate the integration story in a greenfield repo.
* Every contract, validator, and evidence bug would become a disagreement between mappings instead of a fix to one shared model.

### Alternative 5: Build a broad workflow platform first

Why it is weaker:

* The repository has no implementation baseline, so platform-building would consume most of the hackathon.
* Durable orchestration, multi-tenant state, and generic plugin systems are not necessary to prove the core idea.
* The judges are more likely to believe a narrow governed slice than an unfinished platform narrative.

## Recommended Repository-Level Shape

If the paired efforts remain in one workspace, the cleanest initial layout is:

```text
taskos/
  packages/
    shared-schemas/
    task-contract-studio/
    runtime-controller/
    backend-renderers/
    validators/
    evidence-pack/
  examples/
    ci-fix-task/
```

This is not a hard requirement for the research brief, but it fits the ownership model:

* `shared-schemas` is the explicit seam.
* Studio and Runtime stay independently understandable.
* Demo examples live outside both products and exercise the seam directly.

## Clarifying Questions That Research Cannot Fully Resolve

* Which runtime host is preferred for the demo: CLI-first, local service, or minimal web app?
* Which executor backends matter most to the team beyond the hackathon: Copilot CLI, generic LLM API, or something else?
* Should human approval be part of the first demo path, or should the initial recourse story stay fully automated?

These do not block the architecture recommendation, but they affect the best user experience for the demo slice.

## References

* [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)
* [task-contract-studio-research.md](./task-contract-studio-research.md)
* [assurance-runtime-research.md](./assurance-runtime-research.md)
* [repo-context-research.md](./repo-context-research.md)
* Open Policy Agent overview: <https://www.openpolicyagent.org/docs/latest/>
* OpenTelemetry traces: <https://opentelemetry.io/docs/concepts/signals/traces/>
* W3C PROV overview: <https://www.w3.org/TR/prov-overview/>
* GitHub Copilot CLI overview: <https://docs.github.com/en/copilot/concepts/agents/copilot-cli/about-copilot-cli>

## Remaining Gaps

* The research is sufficient for implementation planning, but it does not yet choose a concrete language and packaging strategy for the first build.
* A follow-on implementation brief should convert the shared artifact list into actual schema files and compatibility tests.
* The primary research document still needs this recommendation synthesized into its final comparative architecture section.