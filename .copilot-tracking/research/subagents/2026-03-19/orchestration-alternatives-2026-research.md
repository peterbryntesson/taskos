# Orchestration Alternatives 2026 Research

## Research Topics and Questions

1. **Burr (apache/burr)** — Lightweight state machine framework. How well does it map to the taskos phase machine? Checkpointing, pause/resume, typed state, dependency footprint, demo transparency.
2. **ControlFlow (PrefectHQ/ControlFlow)** — Agentic AI workflows. Still maintained? Structured outputs, tool permissions, task decomposition.
3. **Magentic (jackmpcollins/magentic)** — Function-call-based LLM integration. Applicability to taskos.
4. **PydanticAI (pydantic/pydantic-ai)** — Pydantic team's agent framework. Integration path with Pydantic v2, structured outputs, tool definitions, result validation, agent/tool model comparison.
5. **Custom controller validation** — Should the custom phase machine decision be confirmed, replaced, or hybridized?

### Context

- taskos runtime is a governed delegation controller, not a generic agent framework
- Key requirement: policy, validation, evidence, approval, recourse as first-class domain artifacts
- First slice: ~8 phases, mostly linear, one approval pause, one repair loop
- LangGraph was rejected because its graph-native execution model reduces demo transparency
- Question: does any newer option offer better visibility than custom at lower build cost

---

## Findings

### 1. Burr (apache/burr)

**Status**: Active — Apache Incubating project (graduated from dagworks-inc/burr). v0.42.0, 1.9k stars, 38 contributors, 72 releases. Apache 2.0 license.

#### State Machine Mapping

Burr explicitly models applications as state machines — the closest conceptual match to the taskos phase machine among all candidates:

- **Actions** = named steps with declared `reads`/`writes` on state
- **Transitions** = edges between actions, with optional conditions (`expr()`, `when()`, `default`)
- **State** = immutable dict-like object, updated via `state.update()` / `state.append()`
- **ApplicationBuilder** defines actions, transitions, entrypoint, state — analogous to a phase machine definition

The taskos ~8-phase linear flow with one approval pause and one repair loop maps directly onto Burr's model.

#### Checkpointing, Pause/Resume, Typed State

- **Persistence**: Built-in pluggable persisters — SQLite, PostgreSQL (`psycopg2`, `asyncpg`), MongoDB, Redis, S3. State is serialized/deserialized at each step boundary.
- **Pause/Resume**: `halt_before`/`halt_after` parameters on `run()`/`iterate()` allow the machine to stop at any named action. `step(inputs={...})` allows re-entry with external data (human-in-the-loop pattern).
- **Typed State**: Optional `pydantic` extra enables Pydantic-based typed state models. Core state is dict-based by default.
- **Serialization/Deserialization**: Pluggable serde system for complex state objects.

#### Dependency Footprint

**Zero core dependencies** — `dependencies = []` in pyproject.toml. This is the lightest possible footprint. All integrations (pydantic, tracking UI, persisters, opentelemetry) are optional extras.

#### Demo Transparency

- **Built-in telemetry UI**: Web-based tracing/monitoring UI shows real-time state machine execution, state at each step, and action traces. Excellent for demos.
- **Step-by-step execution**: `step()`/`iterate()` APIs give complete control. Each step returns `(action, result, state)` tuple — fully inspectable.
- **Graph visualization**: Graphviz integration for static graph rendering.
- **Framework-agnostic**: Burr doesn't mandate any LLM library. You call whatever you want inside action functions.

#### Fit Assessment for taskos

| Criterion | Rating | Notes |
|-----------|--------|-------|
| State machine match | **Excellent** | Direct conceptual mapping |
| Checkpointing/persistence | **Excellent** | Pluggable, production-ready |
| Pause/resume | **Good** | halt_before/halt_after + step inputs |
| Typed state | **Good** | Via pydantic optional dependency |
| Zero dependencies | **Excellent** | Lightest footprint possible |
| Demo transparency | **Excellent** | Built-in UI + step-by-step execution |
| Domain artifact support | **Moderate** | Generic actions — domain concepts need custom layering |

#### Key Limitation

Burr provides a **generic** state machine abstraction. Policy, validation, evidence, approval, and recourse are not first-class concepts — you'd need to build that domain layer on top, similar to a custom controller, but with Burr handling persistence, transitions, and visualization.

---

### 2. ControlFlow (PrefectHQ/ControlFlow)

**Status**: **ARCHIVED** — Repository archived by owner on August 22, 2025. Read-only. The next-generation ControlFlow engine was merged into the [Marvin](https://github.com/prefecthq/marvin) agentic framework.

- Last release: v0.12.1 (February 6, 2025)
- 1.4k stars, 16 contributors
- Apache 2.0 license

#### Assessment

**Disqualified** — dead project. No longer maintained independently. The successor (Marvin) is a different framework with different abstractions. ControlFlow's task-centric approach with structured outputs and Prefect observability was interesting but is no longer a viable choice.

#### Residual Value

ControlFlow's design patterns are worth noting:
- Task-centric architecture with `result_type` for structured outputs
- Automatic LLM-managed conversation threading
- Mix of Python code and agentic tasks in same flow

These patterns have been adopted by PydanticAI (structured outputs, typed agents) making ControlFlow's ideas available through a living framework.

---

### 3. Magentic (jackmpcollins/magentic)

**Status**: Active — v0.41.1 (last week), 2.4k stars, 15 contributors, 65 releases. MIT license.

#### What It Is

Magentic is a **function-call-based LLM integration layer**, not an orchestration framework. It provides:

- `@prompt` / `@chatprompt` decorators to turn Python functions into LLM calls
- **Structured outputs** via Pydantic models as return types — the function signature IS the schema
- `FunctionCall` objects for tool use and `@prompt_chain` for automatic tool resolution
- `StreamedStr` / `AsyncStreamedStr` for streaming
- Multi-provider: OpenAI, Anthropic, Mistral, LiteLLM, Ollama
- Observability via OpenTelemetry / Pydantic Logfire integration

#### Fit Assessment for taskos

| Criterion | Rating | Notes |
|-----------|--------|-------|
| Orchestration | **N/A** | Not an orchestration framework |
| Structured outputs | **Good** | Pydantic-native return types |
| Tool definitions | **Good** | Functions as tools via `functions=` parameter |
| Streaming | **Good** | StreamedStr, async iterables |
| Demo transparency | **Low** | No state machine, no graph, no persistence |

#### Verdict

Magentic operates at the **LLM invocation layer only**. It doesn't provide state management, persistence, pause/resume, or workflow orchestration. It could serve as the LLM call mechanism inside a custom controller or Burr action, but it doesn't compete at the orchestration level.

**PydanticAI provides a superset of Magentic's capabilities** (structured outputs, tool definitions, streaming) with additional orchestration features (pydantic_graph, state persistence, durable execution). Given taskos already uses Pydantic v2, PydanticAI is the more natural choice at this layer.

---

### 4. PydanticAI (pydantic/pydantic-ai)

**Status**: Very active — v1.70.0 (March 17, 2026), **15.6k stars**, 408 contributors, 219 releases. MIT license. Built by the Pydantic team.

#### Overview

PydanticAI is the most feature-rich candidate, consisting of two separable components:

1. **PydanticAI Agent** — LLM agent framework with structured outputs, typed tools, dependency injection, streaming, MCP support, evals, and human-in-the-loop
2. **pydantic_graph** — Typed state machine / graph library using Python type hints (no dependency on pydantic-ai itself)

#### pydantic_graph: State Machine Mapping

pydantic_graph defines nodes as **dataclasses** with a `run()` method. Edges are determined by **return type annotations** — a node returning `NextNode | End[Result]` has exactly those two possible transitions, enforced at compile time by the type checker.

```python
@dataclass
class MyPhase(BaseNode[PhaseState, None, FinalResult]):
    async def run(self, ctx: GraphRunContext[PhaseState]) -> NextPhase | End[FinalResult]:
        # phase logic here
        return NextPhase()
```

This maps directly to the taskos phase machine:
- Each phase = a `BaseNode` subclass (dataclass)
- Phase state = a typed state object passed via `GraphRunContext`
- Transitions = return type annotations (type-checked!)
- Conditional transitions = runtime branching in `run()` with typed return union

#### Checkpointing, Pause/Resume, Human-in-the-Loop

- **State persistence**: `SimpleStatePersistence` (in-memory), `FullStatePersistence` (in-memory with history), `FileStatePersistence` (JSON file), custom via `BaseStatePersistence` ABC
- **Pause/resume**: Graph runs can be interrupted at any node boundary, persisted, and resumed later from persistence — ideal for the approval pause
- **`iter_from_persistence()`**: Resume a graph run from stored state without any external application state
- **Deferred tools with approval**: PydanticAI supports flagging tool calls that require human approval before execution
- **Durable execution**: Native integrations with Temporal, DBOS, Prefect for production fault tolerance

#### Structured Outputs and Tool Model

- **`output_type`** on Agent guarantees Pydantic-validated structured output with automatic LLM retry on validation failure
- **`@agent.tool` / `@agent.tool_plain`** decorators with docstring-extracted parameter descriptions
- **Dependency injection** via `RunContext[DepsType]` — type-safe, analogous to taskos contract model
- **Toolsets**: Grouped tool collections including MCP server tools
- **TestModel**: Built-in test model for unit testing without LLM calls

#### Demo Transparency

- **Nodes are plain dataclasses** — each phase's logic is a readable `run()` method, not hidden in a graph DSL
- **Mermaid diagram generation** — `Graph.mermaid_code()` produces state diagrams with edge labels and node notes
- **GraphRun iteration** — `async for node in run:` gives step-by-step visibility into execution
- **FullStatePersistence** records complete execution history: `[step.node for step in persistence.history]`
- **Pydantic Logfire** integration for OpenTelemetry-based tracing

#### Pydantic v2 Integration

Since taskos already uses Pydantic v2:
- PydanticAI outputs are Pydantic models — natural fit for taskos domain contracts
- pydantic_graph state objects can be Pydantic models or dataclasses
- Tool parameters use Pydantic validation
- No impedance mismatch — same validation/serialization layer throughout

#### Fit Assessment for taskos

| Criterion | Rating | Notes |
|-----------|--------|-------|
| State machine match | **Excellent** | pydantic_graph nodes = phases, type-checked edges |
| Checkpointing/persistence | **Excellent** | Pluggable, including file and custom DB |
| Pause/resume | **Excellent** | Native persistence-based pause/resume |
| Typed state | **Excellent** | Dataclass/Pydantic state with generics |
| Dependency footprint | **Moderate** | pydantic_graph has minimal deps; pydantic_ai adds LLM SDKs |
| Demo transparency | **Excellent** | Dataclass nodes, mermaid diagrams, step iteration, execution history |
| Domain artifact support | **Good** | Typed nodes and state enable domain modeling; tool approval for governance |
| LLM integration | **Excellent** | Structured outputs, tool definitions, result validation, streaming |
| Evals | **Excellent** | Built-in pydantic_evals framework |
| Ecosystem velocity | **Excellent** | 15.6k stars, 219 releases, backed by Pydantic team |

#### Key Distinction from LangGraph

LangGraph was rejected for taskos because its graph-native execution model reduces demo transparency. **pydantic_graph avoids this pitfall** because:

1. Nodes are plain Python dataclasses, not opaque graph vertices
2. Edges are return type annotations, not a separate graph definition
3. Each node's `run()` method contains the actual logic, not a callback reference
4. No implicit message passing or channel system — explicit state mutations on `ctx.state`
5. Mermaid diagram generation provides visual documentation without requiring a separate graph DSL

---

### 5. Custom Controller Validation

Given the findings above, the original decision should be **refined from pure custom to a hybrid approach**.

#### What Custom Gets Right

- Full control over domain-specific phase semantics
- Policy, validation, evidence, approval, recourse as first-class code artifacts
- Maximum demo transparency — every line of code is purpose-built
- No framework learning curve for new contributors

#### What Custom Would Need to Build

- State persistence (serialize/deserialize at phase boundaries)
- Pause/resume mechanism for approval phase
- Typed state management
- Phase transition logic with conditions
- Execution history / tracing
- Visualization for demos

#### What PydanticAI+pydantic_graph Provides for Free

- All of the above, well-tested, with community support
- Plus: structured LLM output validation, tool definitions, evals, durable execution, mermaid diagrams
- Plus: natural Pydantic v2 integration (no impedance mismatch)
- Plus: the execution model is as transparent as custom code (dataclass nodes with `run()` methods)

---

## Discovered Research Topics

1. **pydantic_graph beta APIs** — Steps, Joins/Reducers, Decisions, Parallel Execution are in beta. These could be relevant for future taskos phases that need parallel validation or multi-step decomposition.
2. **PydanticAI Gateway** — A Pydantic-hosted model router that could simplify multi-model support in taskos.
3. **PydanticAI A2A (Agent2Agent)** — Protocol support that could enable future inter-agent communication if taskos scales to multi-agent patterns.
4. **Burr's Apache Incubating status** — Now under Apache governance; signals maturity but also slower release velocity than PydanticAI.
5. **Marvin (successor to ControlFlow)** — Worth a brief evaluation if the task-centric pattern remains appealing, but not prioritized since PydanticAI covers the same ground.

---

## References and Evidence

| Source | Key Finding |
|--------|-------------|
| [github.com/apache/burr](https://github.com/apache/burr) | Zero-dependency core, Apache Incubating, v0.42.0, 1.9k stars |
| [apache/burr pyproject.toml](https://raw.githubusercontent.com/apache/burr/main/pyproject.toml) | `dependencies = []` confirmed — truly zero core dependencies |
| [burr.apache.org/concepts/state-machine](https://burr.apache.org/concepts/state-machine/) | Step/iterate/run APIs, halt_before/halt_after, inputs for human-in-the-loop |
| [github.com/PrefectHQ/ControlFlow](https://github.com/PrefectHQ/ControlFlow) | "This repository was archived by the owner on Aug 22, 2025" |
| [github.com/jackmpcollins/magentic](https://github.com/jackmpcollins/magentic) | v0.41.1, 2.4k stars, LLM invocation layer only |
| [github.com/pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai) | v1.70.0, 15.6k stars, 408 contributors, includes pydantic_graph |
| [ai.pydantic.dev/graph](https://ai.pydantic.dev/graph) | pydantic_graph: typed nodes, state persistence, human-in-the-loop, mermaid diagrams |
| [ai.pydantic.dev/tools](https://ai.pydantic.dev/tools/) | Tool definitions, structured outputs, deferred tools with approval |
| [ai.pydantic.dev/durable_execution/overview](https://ai.pydantic.dev/durable_execution/overview/) | Temporal, DBOS, Prefect integrations for durable execution |

---

## Clarifying Questions

1. **LLM provider selection**: Which LLM provider(s) will taskos target for the first slice? PydanticAI supports virtually all major providers. This affects dependency footprint (e.g., `pydantic-ai-slim` + only the needed provider SDK).
2. **State persistence backend**: For the first slice, is file-based or in-memory persistence sufficient, or does taskos need a database-backed persister from day one?
3. **pydantic_graph beta tolerance**: The beta APIs (Steps, Joins, Parallel) could simplify future phases. Is the team comfortable depending on beta APIs for non-critical paths?

---

## Executive Recommendation

### Decision: Hybridize — Custom Domain Layer + PydanticAI/pydantic_graph

**The custom phase machine decision should evolve from "pure custom" to "hybrid": use `pydantic_graph` as the phase machine backbone and `PydanticAI Agent` for LLM invocation phases.**

#### Rationale

1. **pydantic_graph IS the custom controller** — but already built, tested, and supported. Each taskos phase becomes a typed `BaseNode` dataclass with a `run()` method. This is exactly the code you'd write in a pure custom controller, but you get persistence, pause/resume, type-checked transitions, and mermaid diagrams for free.

2. **Demo transparency is preserved** — Unlike LangGraph, pydantic_graph nodes are plain Python dataclasses. The execution model is as readable as hand-written code. Mermaid diagrams auto-generate from the type annotations. Execution history is recorded step-by-step.

3. **Natural Pydantic v2 fit** — Since taskos already uses Pydantic v2, PydanticAI introduces zero impedance mismatch. Domain contracts (policy, evidence, approval records) can be Pydantic models used as both graph state fields and LLM structured output types.

4. **PydanticAI Agent for LLM steps** — Instead of hand-coding LLM invocation, tool management, and output validation, the decompose_task and other LLM-calling phases can use `PydanticAI Agent` with typed `output_type` and Pydantic-validated results. This eliminates a significant chunk of custom code.

5. **Ecosystem leverage** — PydanticAI's 15.6k stars, 408 contributors, and rapid release cycle (219 releases) signal a well-maintained, long-lived project backed by the Pydantic team. Burr is solid (zero dependencies, Apache governance) but has a narrower community.

6. **Build cost reduction** — Key components that the custom controller would need to build from scratch are provided by this hybrid:
   - Phase transition management → pydantic_graph
   - State persistence → pydantic_graph persistence
   - Approval pause/resume → pydantic_graph interrupt/resume from persistence
   - LLM structured output → PydanticAI Agent output_type
   - Tool definitions → PydanticAI tool decorators
   - Execution visualization → pydantic_graph mermaid diagrams
   - Testing → PydanticAI TestModel + pydantic_evals

#### What Remains Custom

- **Domain phase definitions**: Each phase (intake, policy_check, decompose, validate_plan, execute, evidence_collect, approval, recourse) is a custom `BaseNode` subclass with domain-specific logic
- **Policy and governance contracts**: Pydantic models defining policy rules, evidence requirements, approval criteria
- **Phase-specific validators**: Custom validation logic that applies domain rules at phase boundaries
- **Event/evidence recording**: Domain-specific audit trail beyond generic execution history

#### Architecture Sketch

```
taskos Phase Machine (pydantic_graph backbone)
├── IntakePhase(BaseNode[DelegationState])
│   └── validates request, returns PolicyCheckPhase
├── PolicyCheckPhase(BaseNode[DelegationState])  
│   └── evaluates governance rules, returns DecomposePhase | RejectEnd
├── DecomposePhase(BaseNode[DelegationState])
│   └── uses PydanticAI Agent with output_type=DecomposedPlan
├── ValidatePlanPhase(BaseNode[DelegationState])
│   └── validates decomposed plan, returns ExecutePhase | RepairPhase
├── ExecutePhase(BaseNode[DelegationState])
│   └── uses PydanticAI Agent with scoped tools
├── EvidenceCollectPhase(BaseNode[DelegationState])
│   └── gathers execution evidence
├── ApprovalPhase(BaseNode[DelegationState])
│   └── persists state, waits for human approval (pause/resume)
└── RecoursePhase(BaseNode[DelegationState, None, DelegationResult])
    └── handles rejection/repair, returns RepairLoop | End[DelegationResult]
```

#### Burr as Alternative

Burr remains a credible alternative to pydantic_graph as the phase machine backbone. Choose Burr if:
- Zero-dependency core is a hard requirement
- The built-in telemetry UI (rather than Logfire) is preferred for demos
- The team prefers dict-based state over typed dataclass state

Choose pydantic_graph if:
- Pydantic v2 alignment matters (it does for taskos)
- Type-checked transitions via return annotations are valued
- PydanticAI Agent integration for LLM phases is desired
- The broader PydanticAI ecosystem (evals, durable execution, A2A) is useful

**For taskos specifically, pydantic_graph + PydanticAI Agent is the stronger choice.**
