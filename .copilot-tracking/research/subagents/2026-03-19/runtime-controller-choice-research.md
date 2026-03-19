---
title: Runtime Controller Choice Research
description: Research-backed recommendation for whether the first taskos checkpointed runtime controller should use LangGraph Python or a minimal custom Python controller
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: overview
keywords:
  - taskos
  - runtime controller
  - langgraph
  - python
  - checkpointing
  - human in the loop
estimated_reading_time: 12
---

## Research Scope

Primary topic: For the taskos AI delegation framework first implementation slice, decide whether the checkpointed runtime controller should use LangGraph Python or a smaller custom Python state machine and checkpoint loop.

Research questions:

1. How well does LangGraph Python fit a governed delegation runtime with policy checkpoints, validators, evidence capture, recourse, and one human approval interrupt?
2. What LangGraph capabilities are materially relevant to interrupts, persistence and checkpointing, human-in-the-loop execution, streaming and event tracing, graph transparency, and implementation complexity?
3. What would a minimal custom Python controller need to implement to satisfy the same first-slice requirements?
4. How do the two options compare on demo transparency, build speed, dependency risk, observability fit, and future extensibility?
5. Which option should be selected for the first slice, and which alternative should be rejected?

## Research Status

Status: Complete

## Executive Recommendation

Select a minimal custom Python controller for the first taskos implementation slice.

Use a small explicit phase machine with persisted checkpoints, typed runtime
artifacts, one approval pause, explicit validator and policy stages, explicit
recourse transitions, and OpenTelemetry-backed step journaling.

Reject LangGraph Python for the first slice.

LangGraph is capable enough for the scenario, but it is stronger as a reusable
workflow runtime than as the clearest way to prove the taskos governance model
in a narrow first demo. The first slice is primarily about making policy,
validation, evidence, approval, and recourse first-class domain artifacts. A
small custom controller preserves that visibility with less framework coupling.

## Inputs Used

Local research inputs:

* [assurance-runtime-research.md](./assurance-runtime-research.md)
* [implementation-stack-research.md](./implementation-stack-research.md)
* [shared-architecture-research.md](./shared-architecture-research.md)
* [approval-gate-research.md](./approval-gate-research.md)
* [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)

Upstream LangGraph references:

* Overview: <https://docs.langchain.com/oss/python/langgraph/overview>
* Persistence: <https://docs.langchain.com/oss/python/langgraph/persistence>
* Interrupts: <https://docs.langchain.com/oss/python/langgraph/interrupts>
* Streaming: <https://docs.langchain.com/oss/python/langgraph/streaming>
* Thinking in LangGraph: <https://docs.langchain.com/oss/python/langgraph/thinking-in-langgraph>
* `interrupt` reference: <https://reference.langchain.com/python/langgraph/types/#langgraph.types.interrupt>
* LangGraph source for interrupt semantics: <https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/langgraph/types.py>
* LangGraph tests for persistence and interrupt behavior: <https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/tests/test_subgraph_persistence.py>
* LangGraph tests for v2 stream and interrupt output separation: <https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/tests/test_stream_v2.py>

## Exact Scenario Being Evaluated

The question is not whether LangGraph is a good orchestration framework in the
abstract. The question is narrower:

* one governed runtime request bound to one published contract
* one pre-execution policy check
* one optional human approval interrupt before the first side effect
* one executor attempt
* one validation stage with explicit artifacts
* one recourse path, preferably repair and revalidate
* one evidence pack containing checkpoints, approvals, validator results,
  policy results, trace references, and final outcome

This is a mostly linear controller with one pause and one bounded loop. It is
not yet a general agent runtime, dynamic graph planner, or multi-actor workflow
engine.

## Workspace Alignment

This recommendation fits the existing research corpus:

* The runtime workstream already recommends a checkpointed controller with OPA,
  OpenTelemetry, typed validators, explicit recourse, and explicit approval
  interrupts rather than opaque retry logic: [assurance-runtime-research.md](./assurance-runtime-research.md)
* The first slice has already been narrowed to one policy-driven approval gate
  before the first side effect and one repair-and-revalidate recourse path:
  [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)
* The stack choice already favors Python-first implementation and typed schema
  artifacts, which makes a small Python controller natural:
  [implementation-stack-research.md](./implementation-stack-research.md)

The repo is still effectively greenfield, so there is no existing orchestration
surface that pushes the decision toward a preselected framework.

## LangGraph Findings

### LangGraph can satisfy the required capabilities

The upstream evidence is clear that LangGraph already supports most of the
mechanics needed for the first slice.

Persistence and replay:

* LangGraph persistence is built around checkpoints written at each super-step.
* It supports thread-scoped state, state history retrieval, replay, time travel,
  and updating state by creating a new checkpoint.
* It exposes concrete checkpoint saver implementations including in-memory,
  SQLite, Postgres, and Cosmos DB variants.
* The persistence docs explicitly position checkpoints as the basis for
  human-in-the-loop, fault tolerance, and replay.

Evidence:

* <https://docs.langchain.com/oss/python/langgraph/persistence>

Human interrupt and approval support:

* `interrupt()` pauses execution and surfaces JSON-serializable payloads to the
  caller.
* Resume happens through `Command(resume=...)` with the same `thread_id`.
* The docs include approve or reject, review and edit, tool-level interrupt, and
  validation loop examples.
* Static `interrupt_before` and `interrupt_after` breakpoints exist for debugging.

Evidence:

* <https://docs.langchain.com/oss/python/langgraph/interrupts>
* <https://reference.langchain.com/python/langgraph/types/#langgraph.types.interrupt>

Streaming and event visibility:

* LangGraph v2 streaming returns typed `StreamPart` records with `type`, `ns`,
  and `data`.
* It can stream `values`, `updates`, `messages`, `custom`, `checkpoints`,
  `tasks`, and `debug` modes.
* It can expose checkpoint and task events directly, not only token streams.

Evidence:

* <https://docs.langchain.com/oss/python/langgraph/streaming>
* <https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/tests/test_stream_v2.py>

Graph transparency:

* LangGraph exposes `get_graph`, `get_state`, `get_state_history`,
  `update_state`, and related APIs.
* The reference API includes a drawable graph representation and JSON schema
  accessors for graph input and output.

Evidence:

* <https://reference.langchain.com/python/langgraph/graphs/#langgraph.graph.state.CompiledStateGraph.get_state>

Implementation ergonomics:

* The docs encourage modeling workflows as nodes plus shared state.
* Routing happens through explicit edges and `Command` returns.
* Retry policy can be attached per node.

Evidence:

* <https://docs.langchain.com/oss/python/langgraph/thinking-in-langgraph>

### LangGraph also introduces specific semantics that matter here

The upstream material shows several semantics that are acceptable, but they are
not free.

Interrupts re-execute node logic:

* `interrupt()` works by raising a special exception.
* On resume, execution restarts from the beginning of the node.
* Any logic before the interrupt runs again.
* Side effects before an interrupt therefore must be idempotent or moved to a
  separate node.

Why that matters for taskos:

* The taskos runtime wants approvals and evidence to be obvious domain events.
* Re-execution semantics are manageable, but they add hidden framework rules to
  a controller that is supposed to be easy to explain during a demo.

Evidence:

* <https://docs.langchain.com/oss/python/langgraph/interrupts>
* <https://reference.langchain.com/python/langgraph/types/#langgraph.types.interrupt>

Checkpointing is graph-native, not domain-native:

* LangGraph checkpoints are built around thread IDs, super-steps, namespaces,
  reducers, and node tasks.
* Those are useful runtime concepts, but they are not the same things as
  taskos attempts, policy decisions, validator runs, approvals, or recourse
  records.

Why that matters for taskos:

* The first slice needs evidence artifacts that read like governance records,
  not graph internals.
* LangGraph can host those records, but it does not replace the need for a
  separate domain event model.

Evidence:

* <https://docs.langchain.com/oss/python/langgraph/persistence>
* <https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/tests/test_subgraph_persistence.py>

Framework complexity is low-level, but still real:

* LangGraph is intentionally low-level relative to higher-level agent libraries.
* Even so, it introduces graph compilation, reducers, thread IDs,
  checkpointer selection, stream versioning, and command-based resume patterns.
* Separate packages are required for durable storage beyond in-memory
  checkpointing.

Why that matters for taskos:

* The first slice only needs a narrow linear controller.
* The team would still have to learn and debug LangGraph-specific execution
  semantics while also defining the taskos domain artifacts.

Evidence:

* <https://docs.langchain.com/oss/python/langgraph/overview>
* <https://docs.langchain.com/oss/python/langgraph/persistence>

## What a Minimal Custom Controller Would Need

The custom option should not be imagined as a vague loop. To match the first
slice requirements, it would need the following concrete pieces.

### Required domain models

The controller needs typed, serializable records for:

* `RuntimeRequest`
* `ControllerCheckpoint`
* `AttemptRecord`
* `PolicyDecision`
* `ApprovalRecord`
* `ValidatorResult`
* `RecourseEvent`
* `EvidenceManifest`
* `FinalOutcome`

These models already fit the wider research direction toward JSON Schema and
typed Python models.

### Required controller phases

The first-slice controller can stay explicit and mostly linear:

1. `created`
2. `policy_checked`
3. `awaiting_approval`
4. `executing`
5. `validating`
6. `recourse_pending`
7. `repairing`
8. `completed`
9. `failed`

This does not require a general DAG engine. A phase enum and a small dispatcher
is enough.

### Required persistence

The controller needs a persistence interface with methods roughly equivalent to:

* `save_checkpoint(checkpoint)`
* `load_latest(run_id)`
* `append_event(run_id, event)`
* `list_history(run_id)`

For the first slice, a file-backed JSON store or SQLite-backed store is enough.
It does not need distributed coordination or multi-worker scheduling.

### Required pause and resume behavior

The custom controller needs:

* a stable `run_id`
* a persisted phase and checkpoint payload
* a way to mark a run as waiting for approval
* a resume API or CLI command that attaches the human decision and restarts the
  dispatcher from the persisted phase

This is simpler than stack suspension because the controller can resume by phase
instead of by re-running part of a Python function.

### Required observability

The controller needs:

* one OpenTelemetry span per phase
* a structured step journal with timestamps and outcome codes
* digest references to inputs, outputs, validator artifacts, and approval data

This matches the existing evidence-pack direction more directly than a generic
workflow trace alone.

### Required recourse handling

The controller needs explicit recourse policy, not implicit retry semantics:

* if validation fails and repair is allowed, emit a `RecourseEvent`, produce a
  repair attempt, and re-run validation
* if repair is disallowed or fails, escalate or fail

The first slice only needs one bounded loop. It does not need parallel fan-out,
  generalized rollback, or nested graph orchestration.

## What the Custom Controller Does Not Need Yet

To stay honest about scope, the custom controller should not implement the
features that make LangGraph compelling for broader agent systems.

It does not need:

* arbitrary graph compilation
* parallel branch interrupts
* nested subgraphs
* memory across unrelated threads
* generic reducer semantics
* generalized task queues
* built-in agent abstractions

That boundary is exactly why a custom controller remains feasible for the first
slice.

## Comparison

| Dimension | LangGraph Python | Minimal custom Python controller | Assessment for first slice |
| --- | --- | --- | --- |
| Capability fit | Strong. Native interrupts, checkpoints, replay, stream events | Strong enough for the narrowed slice if implemented intentionally | Tie on minimum viable capability |
| Build speed | Fast if the team accepts LangGraph's model immediately | Fast for a narrow linear controller because there is less framework learning | Slight edge to custom |
| Demo transparency | Medium. Good graph introspection, but runtime semantics are graph-centric | High. Phases and evidence records can map one-to-one to the demo story | Edge to custom |
| Dependency risk | Medium. Additional framework and optional checkpointer packages | Low. Only local domain code plus chosen persistence and telemetry libraries | Edge to custom |
| Observability fit | Good. Streaming, tasks, checkpoints, debug modes, LangSmith support | Very good for taskos because traces and evidence can be emitted as domain events directly | Slight edge to custom |
| Human approval support | Strong. `interrupt()` and resume are mature and documented | Strong enough with one explicit waiting phase | Tie for first slice |
| Recourse modeling | Possible, but taskos still has to model recourse explicitly on top | Natural. Recourse is just another explicit controller phase | Edge to custom |
| Future extensibility | Better if the runtime later grows into richer graphs, nested flows, or many interrupts | Good while the controller stays mostly linear; weaker for complex orchestration | Edge to LangGraph |
| Migration flexibility | Harder to remove once domain semantics are entangled with graph semantics | Easier to wrap or replace later because domain artifacts remain primary | Edge to custom |

## Selected Recommendation Rationale

Choose the minimal custom Python controller because the first slice is a
governance demonstration more than an orchestration demonstration.

The decisive reasons are:

* The first slice has one human interrupt, one bounded recourse path, and one
  linear evidence story. That is below the threshold where a graph runtime is
  clearly worth its extra model.
* taskos needs explicit, inspectable domain artifacts for policy decisions,
  approvals, validator results, recourse events, and evidence manifests.
  Those should be the primary runtime model rather than records derived from a
  graph runtime.
* LangGraph interrupt semantics require node re-execution and careful placement
  of side effects. That is workable, but it adds explanation cost precisely
  where the demo should feel simplest.
* A custom phase machine keeps pause and resume semantics obvious: the runtime
  is waiting on approval because its persisted phase says so, not because a node
  is suspended behind a framework-specific interrupt exception.
* The migration path is favorable. If taskos later needs nested subflows,
  richer pause points, or graph-native branching, the domain artifacts from the
  custom controller can be embedded inside LangGraph nodes. The reverse path,
  extracting a clean domain controller after baking graph semantics into the
  runtime, is harder.

## Rejected Alternative Rationale

Reject LangGraph Python for the first slice, not because it is weak, but because
it is too much runtime substrate for the exact problem being proved now.

LangGraph would be the stronger choice if any of these became first-slice
requirements:

* multiple human interrupts across different branches
* nested subflows or reusable subgraphs
* concurrent execution paths
* built-in replay tooling as a core demo feature
* a strong desire to standardize on LangSmith-native runtime inspection early

Those are plausible later requirements. They are not the current narrow slice.

## Concrete Implementation Implications

If the custom controller is selected, the first slice should implement this
shape.

### Controller API

Expose a narrow runtime service or module with operations such as:

* `start_run(contract_ref, inputs)`
* `resume_run(run_id, approval_or_recourse_input)`
* `get_run_state(run_id)`
* `get_run_history(run_id)`
* `build_evidence_manifest(run_id)`

### Controller internals

Implement:

* a phase dispatcher keyed by persisted phase enum
* an executor adapter interface
* an OPA policy adapter
* a validator pipeline adapter
* a checkpoint repository
* an evidence manifest builder
* a recourse policy function

### Approval design

Implement the single approval gate as:

1. pre-execution policy result indicates approval required
2. checkpoint persisted with `awaiting_approval`
3. approval payload written as `ApprovalRecord`
4. dispatcher resumes to `executing` or `failed`

This directly supports the research recommendation from
[approval-gate-research.md](./approval-gate-research.md).

### Observability design

Use OpenTelemetry spans around each controller phase and persist a structured
event log that references:

* contract digest
* request digest
* checkpoint IDs
* policy result IDs
* validator result IDs
* approval result IDs
* recourse event IDs
* final outcome ID

### Persistence choice for the demo

Start with file-backed JSON or SQLite checkpoints. LangGraph's storage variety
proves that richer durability is possible later, but the first slice only needs
restartable local durability and replayable history.

## Most Important Evidence

The most decision-relevant evidence is this:

1. LangGraph explicitly supports human interrupts, durable checkpoints, replay,
   state inspection, and streaming task and checkpoint events.
2. LangGraph interrupts resume by re-executing node logic from the start of the
   node, which creates an explanation and idempotency burden around side effects.
3. LangGraph checkpoints are graph-oriented objects based on threads,
   super-steps, tasks, and namespaces, while taskos needs domain-oriented
   artifacts for governance and evidence.
4. The first slice is narrow enough that a simple phase machine can match the
   requirements without implementing general graph execution.

## Remaining Uncertainty

The main remaining uncertainty is not about the recommendation itself. It is
about how much demo tooling should ship with the first controller.

Open questions that do not block the recommendation:

* Should the initial checkpoint store be JSON files or SQLite?
* Should replay be implemented in the first slice or deferred to a later hardening pass?
* Should the first demo expose a live event stream, or is a post-run evidence viewer enough?

If those answers change toward richer live orchestration, LangGraph becomes more
attractive. With the currently researched slice, the custom controller remains
the better choice.

## Recommended Follow-On Research

* Define the exact checkpoint schema for the custom controller.
* Define the runtime event taxonomy that feeds both OpenTelemetry and the
  evidence manifest.
* Decide between JSON-file and SQLite checkpoint persistence.
* Draft the controller phase enum and transition table.
* Define the `ApprovalRecord`, `RecourseEvent`, and `FinalOutcome` schemas.

## Clarifying Questions

No blocking clarifying questions remain for the controller choice itself.
