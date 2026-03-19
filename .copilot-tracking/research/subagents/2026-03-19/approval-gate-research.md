---
title: Approval Gate Research for the AI Delegation Framework First Demo Slice
description: Research analysis on whether the first AI Delegation Framework demo slice should include a human approval gate, where it should sit, and what tradeoffs it creates.
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: reference
keywords:
  - ai delegation framework
  - approval gate
  - human in the loop
  - governance
  - demo slice
estimated_reading_time: 8
---

## Research scope

This subagent research document evaluates whether the first demo slice of the AI Delegation Framework should include a human approval gate or defer it.

## Research questions

1. Should the first slice include a human approval gate or defer it?
2. If included, where should it sit in the control flow and what minimal UX or CLI interaction is required?
3. What governance value does it add versus delivery complexity?
4. What single recommendation should be made for the first demo, and what alternative should be deferred?

## Local sources to review

* .copilot-tracking/research/2026-03-19/ai-delegation-framework-research.md
* .copilot-tracking/research/subagents/2026-03-19/assurance-runtime-research.md
* .copilot-tracking/research/subagents/2026-03-19/shared-architecture-research.md
* .copilot-tracking/research/subagents/2026-03-19/delegation-theory-research.md

## External sources to review

* Human-in-the-loop and approval-pattern guidance from external product and agent-platform documentation if local evidence is insufficient

## Inputs used

Local research inputs:

* .copilot-tracking/research/2026-03-19/ai-delegation-framework-research.md
* .copilot-tracking/research/subagents/2026-03-19/assurance-runtime-research.md
* .copilot-tracking/research/subagents/2026-03-19/shared-architecture-research.md
* .copilot-tracking/research/subagents/2026-03-19/delegation-theory-research.md
* .copilot-tracking/research/subagents/2026-03-19/task-contract-studio-research.md

External references:

* Temporal workflow message passing guidance: <https://docs.temporal.io/encyclopedia/workflow-message-passing>
* Temporal observability guidance: <https://docs.temporal.io/evaluate/development-production-features/observability>
* LangGraph overview and human-in-the-loop positioning: <https://github.com/langchain-ai/langgraph>
* DeepMind Intelligent AI Delegation paper: <https://arxiv.org/html/2602.11865v1>

## Research status

Status: Complete

## Executive recommendation

The first demo slice should include a human approval gate, but only as a single policy-driven interrupt placed before the first side effect.

That recommendation is narrower than a full approval workflow. The first slice should not attempt multi-step approval orchestration, rich web UI, approval queues, or multiple gate types. It should demonstrate one clear governance claim: policy can require human approval before the runtime performs a side-effecting action, the runtime pauses cleanly, the human decision is recorded as evidence, and execution resumes or aborts accordingly.

## Findings

### 1. The local research already treats approvals as part of the runtime, not the authoring path

The architecture split is consistent across the local research set:

* Task Contract Studio owns contract authoring and rendering
* The Runtime owns policy checks, execution, validators, evidence, approvals, and recourse

That matters because approval is not a document-authoring concern. It is a runtime control concern triggered by policy obligations or risk posture. Adding a single gate to the first demo does not blur the project boundary. It reinforces it.

### 2. Approval has the highest value when it sits after policy and before side effects

The approval-specific findings are unusually consistent:

* The runtime research recommends a pre-execution risk gate after policy evaluation and before side effects
* The same research warns against placing approval only at the end because the highest-value gate is before damage can occur
* The shared architecture research says the runtime should pause for approval if policy returns obligations before side-effecting execution

This placement is stronger than an end-of-run approval for the first demo because it proves bounded authority transfer instead of retrospective review only.

### 3. A minimal approval gate adds strong governance evidence for moderate implementation cost

Governance value added by a single gate:

* demonstrates meaningful human control rather than fully autonomous execution
* makes policy obligations visible and actionable
* proves the runtime can pause, resume, and record accountable human intervention
* produces an approval artifact that fits naturally into the evidence manifest
* strengthens the demo narrative that delegation is a governed control loop, not prompt orchestration

Delivery cost added by a single gate:

* one interrupt or checkpoint in the runtime state machine
* one minimal CLI prompt or equivalent terminal interaction
* one approval record schema and evidence entry
* one resume or abort path

The cost becomes much higher only when the team tries to add more than one gate, a richer review UI, or asynchronous approval routing. That larger workflow should be deferred.

### 4. External workflow patterns support a narrow pause-resume design

The external workflow references support the minimal implementation direction:

* Temporal distinguishes asynchronous and synchronous workflow messages and explicitly supports tracked write requests through Updates, which maps well to a synchronous approval decision recorded in workflow history
* Temporal observability guidance reinforces the value of state visibility, tracing, logging, and auditability for workflow decisions
* LangGraph positions human-in-the-loop as an interruptible, stateful workflow capability, which matches the local recommendation for a checkpointed runtime with explicit pause and resume semantics

These sources do not force a specific platform choice for the first slice. They do support the shape of the control flow: pause at a checkpoint, collect a tracked decision, then resume with preserved state.

### 5. DeepMind's delegation framing supports one calibrated gate, not blanket approval everywhere

The delegation-theory research adds an important constraint. Human control should be context-aware and should add enough friction to catch high-risk failures without causing approval fatigue.

That argues against either extreme:

* no approval at all, which weakens the governance claim
* approval on every action, which adds noise and undermines the risk-adaptive story

For the first demo, one calibrated gate before the first side effect is the best fit with that guidance.

## Answers to the research questions

### 1. Should the first slice include a human approval gate or defer it?

Include it, but only as a single minimal gate.

Reasoning:

* The first demo is supposed to prove governed delegation rather than prompt orchestration only.
* Approval is the most visible proof that runtime policy can attenuate authority and require meaningful human control.
* A single gate is small enough to fit the narrow vertical slice if implemented as a CLI interrupt instead of a full approval subsystem.
* The primary research already treats approval as valuable but potentially complex. Narrowing the scope to one gate resolves that tension.

### 2. If included, where should it sit in the control flow and what minimal UX or CLI interaction is required?

Recommended placement:

```text
plain-english task
  -> contract generation
  -> runtime request envelope
  -> pre-execution policy check
  -> if obligations include human approval and execution includes side effects:
       pause at approval checkpoint
       show summary
       collect decision
  -> execute bounded side-effecting step
  -> validation
  -> recourse
  -> evidence pack
```

The gate should trigger only when both conditions are true:

* policy returns an obligation such as `human_approval_required`
* the next step includes a declared side effect, such as file edits, commit creation, deployment, or an external system mutation

Minimal UX or CLI interaction for the first demo:

* show contract ID and task title
* show a short risk summary
* show intended side effects and target scope
* show allowed tools relevant to the next step
* show the specific artifact digest or plan digest being approved
* present `approve` and `reject` options
* optionally capture a short rationale string

Minimum evidence to record:

* gate ID
* approver identity
* approved target digest
* decision
* rationale, if entered
* timestamp

Anything beyond that, such as diff visualization, asynchronous inboxes, role-based routing, or multi-party approvals, should be deferred.

### 3. What governance value does it add versus delivery complexity?

Governance value is high relative to the cost of one narrow gate.

Value:

* proves the runtime can enforce dynamic cognitive friction when risk warrants it
* creates a clean link between policy obligations and human authority
* turns approval into inspectable evidence rather than an implicit social process
* makes the demo legible to enterprise reviewers who expect pause-resume controls for side effects

Complexity:

* moderate when limited to one synchronous checkpoint in a CLI flow
* high if expanded into a full approval framework with multiple stages, asynchronous routing, or broad UI work

Net assessment:

* a single gate is worth the cost
* a generalized approval system is not worth the cost in the first slice

### 4. What single recommendation should be made for the first demo, and what alternative should be deferred?

Recommended first-demo decision:

* Include one pre-side-effect approval gate implemented as a policy-driven runtime interrupt in a CLI-first flow.

Deferred alternative:

* Defer multi-gate approval workflows, post-validation or pre-commit approval gates, asynchronous reviewer routing, richer review UI, and generalized human escalation workflows until the second slice.

## Key discoveries

* Approval belongs in the runtime control loop, not in Task Contract Studio.
* The highest-value placement is after policy evaluation and before the first side effect.
* A single gate materially improves the governance story while preserving the narrow-slice delivery plan.
* The evidence model already has a natural home for approval records, so approval does not require a parallel audit subsystem.
* DeepMind's meaningful human control guidance supports calibrated approval points rather than universal approval.

## Implementation notes for the first demo

Recommended contract or policy hooks:

* `permissions.side_effects`
* `delegation_policy.human_intervention_points`
* policy obligation such as `human_approval_required`

Recommended runtime states:

1. `policy_checked`
2. `awaiting_approval`
3. `approved_for_execution` or `rejected`
4. `executing`
5. `validated`
6. `completed_with_evidence` or `aborted_with_evidence`

Recommended CLI shape:

```text
Approval required
Task: Update CI workflow
Contract: task_fix_ci_workflow_001
Risk: side-effecting file edits in .github/workflows/**
Approving digest: sha256:abcd...
Allowed tools: edit workflow files, run lint, run unit tests
Decision [approve/reject]:
Rationale (optional):
```

This is enough to prove the control without dragging the first slice into interface work.

## References and evidence

Local evidence:

* The primary framework research makes approval optional in the flow but explicitly places it after policy and before execution when obligations require it.
* The runtime research recommends explicit interrupts at pre-run and pre-side-effect stages and states that the highest-value gate is before side effects.
* The shared architecture research assigns approval ownership to the Runtime and places the pause before side-effecting execution when policy returns obligations.
* The delegation-theory research recommends meaningful human control with enough friction to catch high-risk failures without causing approval fatigue.

External evidence:

* Temporal supports tracked workflow messages and strong observability, which supports a recorded synchronous approval decision.
* LangGraph explicitly positions human-in-the-loop as part of durable, stateful execution with pause and resume semantics.

## Next research

* Define the exact contract and policy fields that trigger the approval gate in the implementation slice
* Choose whether the first demo records approver identity from environment context, CLI input, or a stub operator profile
* Define whether rejection leads directly to `aborted_with_evidence` or allows one request-for-revision path in slice two
* Decide whether the first demo artifact to approve is a plan digest, a side-effect manifest, or a candidate patch digest

## Clarifying questions

None required to complete this research. One implementation choice remains open: whether the first gate approves the planned side-effect set before execution or approves a candidate patch digest immediately before applying it.