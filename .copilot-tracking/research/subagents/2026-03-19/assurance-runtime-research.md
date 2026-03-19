<!-- markdownlint-disable-file -->
---
title: Assurance Runtime Research
description: Research findings for the Assurance, Evidence, and Recourse Runtime workstream in the AI Delegation Framework
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: overview
keywords:
  - ai delegation
  - assurance runtime
  - evidence pack
  - recourse
  - provenance
estimated_reading_time: 10
---

## Research Scope

Research topic: Project AI Delegation Framework: Assurance, Evidence, and Recourse Runtime.

Research questions:

1. What architecture best supports pre-execution policy checks, in-flight logging and trace capture, output validation, evidence pack generation, and automated recourse?
2. Which recourse patterns are most credible for the hackathon demo, and how should they be triggered and recorded?
3. What evidence model should be captured per task so outcomes are inspectable and independently validated?
4. Where should human approval gates fit in the control flow?
5. What alternatives exist for validators, evidence packaging, and recourse orchestration, and which one is strongest for a hackathon deliverable?

## Workspace Findings

### File Analysis

* Workspace content is minimal. The only discovered project artifact is the primary research scaffold at `.copilot-tracking/research/2026-03-19/ai-delegation-framework-research.md`.
* No implementation code, runtime, or schema assets were present in the workspace during this pass.
* Repository-local researcher instructions were not present. Fallback guidance and the fallback agent definition were loaded from the hve-core extension location.

### Code Search Results

* Search for `delegation|evidence pack|recourse|validator|assurance` only matched the primary research scaffold.
* Conclusion: this subagent output should assume greenfield implementation rather than fitting into an existing runtime.

## External Research Log

### Trace and observability patterns

* OpenTelemetry traces define spans with trace IDs, parent-child relationships, attributes, events, links, and status. This is a good fit for step-level runtime evidence because it gives correlation, hierarchy, and time semantics rather than flat logs.
  * Source: <https://opentelemetry.io/docs/concepts/signals/traces/>

### Structured schema validation

* JSON Schema is a standard, declarative way to define structure and constraints for JSON and is supported by a broad validator ecosystem.
* It is well-suited for contracts, runtime envelopes, validator outputs, and evidence manifests because the same schema can be used for generation, validation, and documentation.
  * Source: <https://json-schema.org/overview/what-is-jsonschema>

### Policy decision layer

* Open Policy Agent decouples policy decision-making from enforcement, accepts arbitrary structured JSON input, and can return structured decisions rather than only allow or deny.
* OPA examples explicitly show returning violation lists, which is directly useful for pre-execution gating and output policy checks.
  * Source: <https://www.openpolicyagent.org/docs/latest/>

### Provenance and evidence semantics

* W3C PROV models provenance around entities, activities, and agents, plus derivation, attribution, association, delegation, and bundles.
* Bundles are especially relevant because they provide a standard way to represent provenance of provenance, which maps well to an evidence pack manifest that describes the evidence pack itself.
  * Source: <https://www.w3.org/TR/prov-dm/>
  * Source: <https://www.w3.org/TR/prov-overview/>

### Evidence packaging and attestation patterns

* in-toto is designed to make it transparent what steps were performed, by whom, and in what order across a supply chain. Its conceptual model is valuable for step attestations and ordered evidence.
* SLSA emphasizes provenance generation as the first practical on-ramp to stronger artifact integrity and assurance.
  * Source: <https://in-toto.io/>
  * Source: <https://slsa.dev/>

### Durable workflow, approvals, and pause-resume orchestration

* Temporal supports tracked workflow state, observability, and explicit asynchronous or synchronous workflow messaging through Signals, Queries, and Updates.
* LangGraph provides durable execution, human-in-the-loop interrupts, checkpointing, and replay semantics. The repo shows interrupts before and after nodes, persisted checkpoints, replay, and explicit resume semantics.
  * Source: <https://docs.temporal.io/encyclopedia/workflow-message-passing>
  * Source: <https://docs.temporal.io/evaluate/development-production-features/observability>
  * Source: <https://github.com/langchain-ai/langgraph>

### Output validation alternatives

* Pydantic is practical for typed model validation and schema generation, including generating JSON Schema from response models.
* Guardrails provides pre-built input and output validators, but it is more framework-specific and less transparent than a plain schema-plus-policy stack.
  * Source: <https://pydantic.dev/articles/llm-intro>
  * Source: <https://www.guardrailsai.com/docs>

## Key Discoveries

### 1. The runtime should separate policy decisions from execution control

The cleanest architecture is not a single monolith that both executes and judges. The runtime should have four explicit layers:

1. Contract and request envelope
2. Control loop and state machine
3. Validators and policy engines
4. Evidence store and evidence pack builder

This separation matters because policy checks, validation, evidence generation, and recourse are all easier to inspect when each produces explicit structured outputs.

### 2. A PROV-inspired evidence model is a better fit than ad hoc logs

The strongest conceptual match for delegated AI work is:

* Task contract as a `prov:Plan`-like entity
* Runtime attempt as a `prov:Activity`
* Outputs, logs, traces, policy results, and validator results as entities derived from that activity
* Human or software controller, agent runtime, and validators as agents
* A final evidence bundle as provenance of provenance

This gives the project a principled evidence story without forcing the demo to implement the whole PROV family.

### 3. A hackathon demo should prefer explicit checkpoints and interrupts over hidden retries

The most credible demo is one where the audience can see:

* pre-execution decision
* execution start
* step trace
* validation result
* recourse trigger
* approval or retry
* final evidence pack

That is more persuasive than an opaque agent that claims it handled failure internally.

### 4. The strongest hackathon architecture is lighter than the strongest long-term architecture

Long-term, Temporal is the most robust orchestration option because it gives durable histories, strong pause-resume semantics, and operational visibility. For a hackathon, it is heavier than necessary.

For the demo, LangGraph-style checkpointed interrupts or an equivalent explicit state machine is the better choice because it demonstrates:

* durable checkpoints
* human approval gates
* resumable recourse
* replayable execution

without the integration weight of a full workflow platform.

## Recommended Architecture

### Decisive recommendation

Use a checkpointed controller runtime with these components:

1. A task contract and runtime envelope defined in JSON Schema and materialized in strongly typed models.
2. OPA as the policy engine for pre-execution checks and post-execution policy validation.
3. OpenTelemetry spans and structured event logs for in-flight trace capture.
4. Pydantic or equivalent typed validators for output shape and semantic field checks.
5. A PROV-inspired evidence pack manifest that references all artifacts by digest.
6. A small explicit recourse state machine with three demo-grade recourse paths: repair, retry, escalate.
7. Human approval gates implemented as explicit interrupts at pre-run and pre-side-effect stages.

### Why this is the strongest hackathon choice

* It is inspectable. Every decision becomes a typed artifact.
* It is credible. OPA, OpenTelemetry, JSON Schema, and PROV are recognized patterns rather than custom jargon.
* It is buildable. Each part has mature tooling and can be demonstrated independently.
* It is extensible. The same evidence and policy boundaries can later be moved under Temporal or another workflow engine.

### Control flow

```text
Task Request
  -> Contract Normalize
  -> Pre-Execution Policy Check
  -> Human Approval Gate (if required by risk or side effects)
  -> Execute Attempt
  -> Emit Trace Events and Step Logs
  -> Output Validation
  -> Post-Execution Policy Check
  -> Recourse Decision
      -> accept
      -> repair and revalidate
      -> retry with revised execution settings
      -> escalate to human
      -> abort and package failure evidence
  -> Evidence Pack Build
  -> Final Decision
```

### Architecture sketch

```mermaid
flowchart TD
    A[Task Contract] --> B[Policy Gateway]
    B --> C{Allowed?}
    C -->|No| Z[Failure Evidence Pack]
    C -->|Yes| D[Approval Gate]
    D -->|Approved or not required| E[Execution Controller]
    E --> F[Executor Backend]
    E --> G[OpenTelemetry Trace]
    E --> H[Structured Step Journal]
    F --> I[Candidate Output]
    I --> J[Schema Validator]
    I --> K[Policy Validator]
    J --> L{Validation OK?}
    K --> L
    L -->|Yes| M[Evidence Pack Builder]
    L -->|No| N[Recourse Engine]
    N -->|Repair or Retry| E
    N -->|Escalate| O[Human Review]
    O -->|Resume| E
    N -->|Abort| Z
    M --> P[Final Outcome]
    Z --> P
```

## Credible Recourse Patterns

### Recommended demo set

#### 1. Repair and revalidate

Trigger:

* Output schema failure
* Missing required fields
* Policy violation that can be corrected without rerunning all tools

Mechanism:

* Generate a constrained repair prompt or repair function using validator errors as input
* Produce a new candidate output only
* Re-run validation and record whether the repair fixed the defect

Why it is credible:

* Deterministic trigger
* Clear success criterion
* Low blast radius

Record in evidence:

* triggering validator IDs
* repair strategy ID
* before and after output digests
* validator delta

#### 2. Retry with revised execution settings

Trigger:

* transient tool failure
* timeout
* incomplete trace due to connector error
* low-confidence validator score when a second attempt is acceptable

Mechanism:

* re-run full attempt with changed execution profile such as lower temperature, different tool budget, or narrower prompt

Why it is credible:

* Common operational practice
* Easy to show in demo history

Record in evidence:

* retry reason
* previous attempt ID
* changed execution parameters
* new attempt ID and outcome

#### 3. Human escalation interrupt

Trigger:

* high-risk side effect
* repeated validator failure
* policy obligation requiring approval
* ambiguous or conflicting evidence

Mechanism:

* pause workflow
* surface plan, traces, validator findings, and recommended action
* collect approval, rejection, or requested edit

Why it is credible:

* Strongest governance signal for a demo
* Maps directly to real enterprise control expectations

Record in evidence:

* approver identity
* timestamp
* approved artifact digest
* approval decision and rationale
* any edits requested or overrides applied

### Additional optional pattern

#### Safe abort with full failure packaging

Trigger:

* hard policy deny
* exhausted retries
* human rejection

Mechanism:

* stop execution and generate evidence pack marked as failed

This is worth including because a trustworthy system must fail legibly, not only succeed legibly.

## Evidence Model Per Task

### Minimum required entities

Each task should capture the following evidence objects.

| Entity | Purpose | Required fields |
| --- | --- | --- |
| Task contract | Declares intent and constraints | contract ID, version, goals, allowed tools, prohibited actions, required approvals, output schema ref |
| Execution envelope | Binds contract to a specific attempt | task ID, attempt ID, executor, model, tool config, environment summary |
| Policy decision | Captures pre or post policy evaluation | policy bundle version, decision, obligations, violation list, input digest |
| Trace bundle | Captures in-flight behavior | trace ID, span IDs, step names, timestamps, status, correlated attempt ID |
| Output artifact | Candidate or final result | output digest, schema version, content location, generated-at |
| Validation report | Captures validator findings | validator ID, validator version, pass or fail, errors, warnings, score if applicable |
| Recourse record | Explains any intervention | recourse type, trigger, action taken, parent attempt, child attempt, operator if human |
| Approval record | Captures human gate decisions | gate ID, approver, approved target digest, decision, rationale, timestamp |
| Evidence manifest | Package index for independent review | manifest version, subject digests, artifact list, provenance links |

### Recommended manifest structure

```json
{
  "manifest_version": "1.0",
  "task_id": "task_123",
  "attempt_id": "attempt_002",
  "status": "accepted",
  "contract": {
    "id": "contract_5",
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
  "outputs": [
    {
      "name": "final_output.json",
      "sha256": "...",
      "schema": "delivery.schema.json"
    }
  ],
  "validations": [
    {
      "validator": "schema",
      "result": "pass",
      "artifact": "validation-schema.json",
      "sha256": "..."
    },
    {
      "validator": "policy",
      "result": "pass",
      "artifact": "validation-policy.json",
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
  "provenance": {
    "activity_id": "attempt_002",
    "agents": ["runtime", "validator.schema", "validator.policy"]
  }
}
```

### Independent validation requirement

An external reviewer should be able to verify four things without trusting the runtime UI:

1. What plan or contract was authorized
2. What was actually executed
3. What validators and policies said
4. Whether the final output matches the accepted artifact digests

That means digests and immutable references matter more than pretty dashboards.

## Human Approval Gates

### Recommended placement

#### Gate 1: Pre-execution risk gate

Place this after policy evaluation and before any side-effecting action.

Use when:

* external systems will be modified
* privileged tools will run
* the policy engine returns obligations such as `human_approval_required`

Why here:

* The approver sees the normalized contract, intended tools, and risk summary before damage can happen.

#### Gate 2: Pre-commit gate for high-impact outputs

Place this after successful validation but before publishing, executing, or committing the final action.

Use when:

* the runtime proposes code changes, deployment changes, finance actions, or customer-facing output

Why here:

* The approver sees the actual output and evidence rather than only the plan.

#### Gate 3: Recourse escalation gate

Place this after automatic recourse is exhausted or when a recourse policy says human judgment is needed.

Use when:

* two automatic retries have failed
* validators disagree
* repair produced semantically questionable but structurally valid output

Why here:

* It keeps automation fast for low-risk work while making unresolved ambiguity explicit.

### What should be shown at a gate

* task goal and contract summary
* tool and side-effect plan
* latest output diff or preview
* policy findings
* validator findings
* recourse history
* recommended action

## Alternatives Evaluated

### Orchestration options

| Option | Strengths | Weaknesses | Assessment |
| --- | --- | --- | --- |
| LangGraph or equivalent checkpointed graph runtime | Native interrupt and resume, visible checkpoints, lightweight demo story | Less enterprise-standard than Temporal, less built-in audit discipline | Best hackathon choice |
| Temporal | Strongest long-term durability, event history, message passing, operational observability | Higher setup and conceptual overhead for a hackathon | Best long-term choice |
| Bespoke state machine with a database table | Fastest to code, fully controllable | Least credible externally, easiest to make ad hoc and under-instrumented | Acceptable only if time pressure is extreme |

### Validator stack options

| Option | Strengths | Weaknesses | Assessment |
| --- | --- | --- | --- |
| JSON Schema plus Pydantic plus OPA | Clear separation of structure and policy, portable, explainable | Requires composing multiple tools | Best overall choice |
| Guardrails validators | Fastest path to rich LLM-specific validators | More framework opinionation, less neutral evidence story | Good optional augmentation |
| CUE-based unified constraints | Elegant single-language constraint model | Smaller mindshare for demo audience, less standard for provenance story | Interesting alternative, not first choice |

### Evidence packaging options

| Option | Strengths | Weaknesses | Assessment |
| --- | --- | --- | --- |
| PROV-inspired manifest plus digested artifacts | Explainable, standards-aligned, easy to demo | Needs custom packaging and verifier conventions | Best hackathon choice |
| in-toto or DSSE attestations for every step | Stronger attestation lineage story | More implementation complexity than needed for demo | Good stretch goal |
| Raw traces and logs only | Easy | Weak independent validation and poor reviewer ergonomics | Not sufficient |

### Recourse orchestration options

| Option | Strengths | Weaknesses | Assessment |
| --- | --- | --- | --- |
| Explicit policy-driven recourse state machine | Deterministic, explainable, auditable | Slightly more upfront design | Best choice |
| LLM decides how to recover | Flexible | Weak assurance, hard to justify or verify | Not credible for this project |
| Manual-only recourse | Safe | Too little automation for the demo goal | Too conservative |

## Pitfalls and Failure Modes

* Do not treat traces as evidence by themselves. Traces show what happened, not whether it complied.
* Do not rely on one validator. Structure, policy, and semantic checks should fail independently.
* Do not make retries invisible. Hidden retries weaken the assurance narrative.
* Do not put human approval only at the end. The highest-value gate is before side effects.
* Do not let the same component both judge and attest without separation in the evidence model.
* Do not overreach on cryptographic claims unless the team also delivers stable signing and verification.

## Example Demo Narrative

The most convincing hackathon demo sequence is:

1. Submit a delegated task with a contract that includes allowed tools and output schema.
2. Show OPA allowing the task but requiring approval for a side-effecting tool.
3. Approve the run and start execution.
4. Show OpenTelemetry trace and step journal updating live.
5. Intentionally cause a validation failure in the first attempt.
6. Show automatic repair or retry being triggered and recorded.
7. Produce a passing output.
8. Export an evidence pack with contract, policy decisions, trace, validator reports, recourse log, and final manifest.
9. Show a simple independent verifier reading the manifest and confirming digests and pass states.

That demo proves governance, observability, recovery, and inspectability in one pass.

## Final Answers to the Research Questions

### 1. Best supporting architecture

The best architecture is a checkpointed controller runtime with separate contract, policy, validation, evidence, and recourse layers. For the hackathon, implement it with LangGraph-style interrupts or an equivalent checkpoint-capable state machine, plus OPA, OpenTelemetry, JSON Schema, and typed validators.

### 2. Most credible recourse patterns

The strongest demo set is:

* repair and revalidate
* retry with revised execution settings
* human escalation interrupt
* safe abort with failure evidence as a fallback path

These should be triggered by validator or policy outputs, not vague model self-assessment, and each should create its own recourse record.

### 3. Evidence model per task

Capture a task contract, execution envelope, policy decisions, traces, outputs, validation reports, recourse records, approval records, and a digest-based evidence manifest. Model them using PROV-inspired entities, activities, agents, derivations, and bundles.

### 4. Placement of human approval gates

Put gates:

* after pre-execution policy checks and before side effects
* after successful validation but before committing high-impact outcomes
* after automatic recourse is exhausted or ambiguity remains

### 5. Strongest alternatives for the hackathon

The strongest hackathon deliverable is:

* orchestration: LangGraph-style checkpointed runtime
* validation: JSON Schema plus Pydantic plus OPA
* evidence packaging: PROV-inspired manifest plus digested artifacts
* recourse orchestration: explicit policy-driven state machine

Temporal, in-toto, and richer attestation formats are the strongest long-term upgrades but are not the best first demo baseline.

## Remaining Gaps

* Exact contract schema for the broader AI Delegation Framework still needs coordination with the Task Contract Studio research track.
* The team still needs to choose whether evidence packs are only local artifacts or also signed attestations.
* The team still needs to define which semantic validators are mandatory versus advisory for the first demo.

## Recommended Next Research

* Define the exact task contract schema shared with Task Contract Studio
* Design a minimal independent verifier CLI for evidence manifests
* Decide whether to include cryptographic signing in the demo or keep digests only
* Define a small library of reusable policy rules and validator IDs for the first scenario set