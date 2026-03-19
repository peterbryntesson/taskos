<!-- markdownlint-disable-file -->
---
title: Agent Protocol Interoperability Research
description: Research on how the taskos AI Delegation Framework contract model should relate to MCP (Model Context Protocol) and A2A (Agent-to-Agent Protocol)
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: overview
keywords:
  - ai delegation
  - model context protocol
  - mcp
  - agent to agent protocol
  - a2a
  - contract interoperability
  - tool permissions
  - agent discovery
estimated_reading_time: 15
---

## Research Scope

Primary document: [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)

Research focus: How the taskos contract model should relate to MCP and A2A, the two dominant agent interoperability protocols as of March 2026.

Research questions:

1. How should the taskos contract model account for MCP? Should tool permissions map to MCP tool definitions? Could executor backends be expressed as MCP servers? Does MCP's tool schema overlap with or strengthen the contract's `permissions.tools` and `scope` fields? What would an MCP-aware contract renderer look like?
2. Is A2A relevant to the taskos delegation model? Does A2A's task lifecycle map to taskos's runtime phases? Could A2A's AgentCard strengthen the contract's `trust_requirements` and capability descriptions?
3. Should the contract format be convertible to or from MCP tool definitions or A2A task cards? What fields would need to change? What interoperability would this enable?

## Research Status

Status: Complete

## Inputs Used

Local research inputs:

- [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)
- [task-contract-studio-research.md](./task-contract-studio-research.md)
- [shared-architecture-research.md](./shared-architecture-research.md)
- [implementation-stack-research.md](./implementation-stack-research.md)
- [delegation-theory-research.md](./delegation-theory-research.md)

External sources:

- MCP specification (2025-03-26): <https://modelcontextprotocol.io/specification/2025-03-26>
- MCP specification (2025-11-25, latest): <https://modelcontextprotocol.io/specification/2025-11-25>
- MCP tools specification: <https://modelcontextprotocol.io/specification/2025-03-26/server/tools>
- MCP architecture overview: <https://modelcontextprotocol.io/docs/learn/architecture>
- MCP lifecycle specification: <https://modelcontextprotocol.io/specification/2025-03-26/basic/lifecycle>
- MCP SDKs: <https://modelcontextprotocol.io/docs/sdk>
- A2A Protocol specification v1.0.0: <https://a2a-protocol.org/latest/specification/>
- A2A key concepts: <https://github.com/a2aproject/A2A/blob/main/docs/topics/key-concepts.md>
- A2A life of a task: <https://github.com/a2aproject/A2A/blob/main/docs/topics/life-of-a-task.md>
- A2A README: <https://github.com/a2aproject/A2A/blob/main/README.md>

## Executive Recommendation

**Add MCP structural awareness to the contract model for the first slice. Defer A2A integration to a later slice.**

The reasoning is:

1. **MCP is directly relevant to the first slice.** The contract already uses `permissions.tools` as a string list (`["write", "shell(git status)", "shell(npm test)"]`). MCP defines tools with `name`, `description`, and `inputSchema` (JSON Schema). The contract's tool permissions should be designed so they can map cleanly to MCP tool names, and the backend renderers should be able to consume or produce MCP-compatible tool definitions. This costs very little now and prevents a painful migration later.

2. **Executor backends are natural MCP servers.** The existing design targets `structured_llm` and `copilot_cli` as execution backends. Both of these can be modeled as MCP servers that expose tools, and the contract renderer becomes an MCP client that discovers and invokes those tools under governance. The Copilot CLI backend already uses `--allow-tool` and `--deny-tool` flags that map directly to MCP tool names.

3. **A2A is architecturally aligned but premature for slice one.** A2A's task lifecycle (submitted → working → completed/failed/canceled) maps well to the taskos runtime phases, and the AgentCard concept strengthens trust_requirements. However, A2A targets agent-to-agent communication across network boundaries with HTTP/gRPC transports, authentication, and discovery. The first taskos slice is a single-workspace local execution model. A2A becomes relevant when taskos supports remote delegation or multi-agent topologies.

4. **The cost of MCP awareness is low; the cost of ignoring it is high.** Aligning `permissions.tools` with MCP naming conventions and JSON Schema for tool inputs requires minimal schema changes. But if the first slice ignores MCP entirely, every tool permission becomes a custom string that must be retroactively mapped when MCP support is added.

### Recommended changes for slice one

- Extend `permissions.tools` from a flat string list to an object that carries `name` and optionally `inputSchema` (JSON Schema), matching MCP's tool definition shape.
- Add an optional `mcp_server` field to `execution.backend_targets` entries so backends can declare themselves as MCP-compatible.
- Design the contract renderer interface so it can be implemented as an MCP client that lists tools from a server and maps them against the contract's permission boundary.
- Preserve the existing simple string format as a shorthand that resolves to MCP-compatible tool names.
- Record A2A compatibility as a future-slice design goal in the contract schema documentation.

### Deferred to later slices

- Full A2A AgentCard generation from contract metadata.
- A2A task lifecycle mapping for cross-agent delegation.
- MCP server discovery and dynamic tool registration.
- Contract-to-A2A-task-card conversion.

## Key Discoveries

### 1. MCP tool definitions overlap strongly with the contract's permissions.tools

MCP defines a tool as:

```json
{
  "name": "get_weather",
  "description": "Get current weather information for a location",
  "inputSchema": {
    "type": "object",
    "properties": {
      "location": {
        "type": "string",
        "description": "City name or zip code"
      }
    },
    "required": ["location"]
  }
}
```

The taskos contract currently uses:

```json
{
  "permissions": {
    "tools": ["write", "shell(git status)", "shell(npm test)"],
    "network": false,
    "side_effects": ["workspace_file_edits"]
  }
}
```

The overlap is in tool naming. MCP tools have a `name` field (unique identifier), and the contract's tool strings (`"write"`, `"shell(git status)"`) are effectively tool names. The gap is that MCP adds `description` and `inputSchema` (JSON Schema), which the contract does not currently carry.

The strengthening opportunity: if `permissions.tools` entries can optionally carry an `inputSchema`, the contract can express not only which tools are allowed but what input shapes are permitted for each tool. This makes the contract's permission boundary machine-validatable at invocation time, not only at authoring time.

### 2. Executor backends map naturally to MCP servers

MCP defines three participants:

- **Host**: The AI application that coordinates MCP clients.
- **Client**: A component that maintains a connection to an MCP server.
- **Server**: A program that provides tools, resources, and prompts.

In the taskos architecture:

- The **Runtime controller** functions as the MCP Host (it orchestrates execution).
- Each **backend renderer** functions as an MCP Client (it connects to an executor).
- Each **executor backend** (structured_llm, copilot_cli) functions as an MCP Server (it exposes tools for the agent to use).

This mapping is structural, not incidental. MCP servers expose tools via `tools/list` and execute them via `tools/call`. The taskos Runtime already performs tool-permission checks before execution and validates results after. The difference is that taskos adds governance (policy checks, evidence, recourse) on top of what MCP provides as a raw transport-and-capability layer.

Copilot CLI is particularly well-aligned because its `--allow-tool='shell(git)'` and `--deny-tool='shell(git push)'` flags already use a naming convention that maps to MCP tool names.

### 3. MCP's JSON Schema for inputSchema is the same draft used by the contract

MCP tool definitions use JSON Schema for `inputSchema`. The taskos contract already uses JSON Schema draft 2020-12 for `outputs.result_schema` and for the canonical contract schema itself. This means the contract and MCP share the same schema language for expressing structure. No translation layer is needed; the contract can embed or reference MCP-compatible tool schemas directly.

### 4. An MCP-aware contract renderer would list tools, filter by permissions, and pass governance context

An MCP-aware contract renderer would work as follows:

1. **Connect** to the executor backend as an MCP client.
2. **List tools** via `tools/list` to discover available capabilities.
3. **Filter** the discovered tools against the contract's `permissions.tools` allowlist.
4. **Reject** any tool not explicitly permitted by the contract.
5. **Render** the instruction pack with only the permitted tool set.
6. **Invoke** tools via `tools/call` during execution, logging each call to the evidence journal.
7. **Validate** tool results against the contract's output schema.

This is a thin layer on top of the existing renderer design. The renderer already compiles the contract into executor-specific instruction packs; MCP awareness means it can dynamically discover what tools are available rather than hardcoding them.

### 5. A2A's task lifecycle maps to taskos runtime phases with gaps

A2A defines these task states:

| A2A TaskState | Description |
|---|---|
| SUBMITTED | Task acknowledged |
| WORKING | Actively being processed |
| INPUT_REQUIRED | Agent needs additional user input |
| AUTH_REQUIRED | Authentication needed to proceed |
| COMPLETED | Finished successfully (terminal) |
| FAILED | Finished with error (terminal) |
| CANCELED | Canceled before completion (terminal) |
| REJECTED | Agent declined the task (terminal) |

The taskos runtime phases (from the research) are:

1. Pre-execution policy check
2. Optional human approval gate
3. Bounded execution
4. Trace and step journal capture
5. Output validation
6. Post-execution policy check
7. Recourse decision
8. Evidence pack assembly

The **mapping** is:

- A2A `SUBMITTED` → taskos phase 1 (pre-execution policy check)
- A2A `WORKING` → taskos phases 3–6 (execution through validation)
- A2A `INPUT_REQUIRED` → taskos approval gate and recourse escalation
- A2A `AUTH_REQUIRED` → maps to taskos `trust_requirements` checks
- A2A `COMPLETED` → taskos successful evidence pack assembly
- A2A `FAILED` → taskos validation failure with no successful recourse
- A2A `REJECTED` → taskos pre-execution policy denial

The **gaps** are:

- A2A has no concept equivalent to taskos's recourse phase (retry_with_tighter_constraints, escalate_to_human).
- A2A has no built-in evidence pack or provenance model.
- A2A treats the agent as opaque; taskos requires white-box transparency for governance.
- A2A's multi-turn interaction (contextId, taskId flow) maps to taskos's recourse and retry semantics but with different ownership semantics.

### 6. A2A's AgentCard could strengthen trust_requirements

A2A's AgentCard is a JSON metadata document describing:

- `name`, `description`, `version`: Agent identity.
- `capabilities`: Supported features (streaming, push notifications).
- `skills`: Array of `AgentSkill` objects with `id`, `name`, `description`, `tags`, `examples`, `inputModes`, `outputModes`.
- `securitySchemes`: Authentication requirements.
- `signatures`: JWS signatures for authenticity verification.

The taskos contract currently has:

```json
{
  "trust_requirements": {
    "minimum_trust_tier": "bounded_local_executor",
    "required_capability_credentials": ["can_edit_workspace", "can_run_tests"]
  }
}
```

The **strengthening opportunity**: an A2A-style AgentCard could serve as the executor's self-description, and the contract's `trust_requirements` could reference specific AgentCard fields (skills, capabilities, security schemes) as prerequisites. This would make trust requirements machine-verifiable against a standard discovery format.

However, this requires the executor backends to publish AgentCards, which is not part of the first slice's local execution model. This is a future-slice concern.

### 7. A2A and MCP are explicitly complementary, not competing

The A2A specification (Appendix B) states:

> "MCP focuses on standardizing how AI models and agents connect to and interact with tools, APIs, data sources, and other external resources... A2A focuses on standardizing how independent, often opaque, AI agents communicate and collaborate with each other as peers."

For taskos:

- **MCP** is relevant to the tool-execution layer: how the executor backends expose and constrain tool capabilities.
- **A2A** is relevant to the delegation layer: how governed tasks are communicated between agents in a multi-agent topology.

The first slice is single-agent with local execution. MCP applies now. A2A applies when the topology expands.

### 8. Contract interoperability: what fields would change

To make the contract convertible to/from MCP tool definitions:

| Current contract field | Change needed | MCP equivalent |
|---|---|---|
| `permissions.tools` (string list) | Extend to array of objects with `name`, optional `description`, optional `inputSchema` | MCP Tool definition |
| `scope.in_bounds` | No change needed; maps to tool descriptions | MCP tool `description` |
| `scope.write_targets` | Could map to MCP resource URIs | MCP Resource `uri` |
| `execution.backend_targets` | Add optional `mcp_server_config` | MCP server connection config |
| `outputs.result_schema` | Already JSON Schema; no change | MCP tool result content |

To make the contract convertible to/from A2A task cards:

| Current contract field | Change needed | A2A equivalent |
|---|---|---|
| `title` + `intent.objective` | No change | A2A Message parts (text) |
| `trust_requirements` | Add optional `agent_card_ref` | A2A AgentCard reference |
| `budget.max_runtime_seconds` | No change | A2A task timeout (implementation-specific) |
| `execution.topology` | Add `multi_agent` option | A2A multi-turn contextId flow |
| Runtime phases | Add state-mapping metadata | A2A TaskState enum |

### 9. MCP Python SDK is Tier 1 and fits the selected stack

MCP provides a Tier 1 Python SDK (`modelcontextprotocol/python-sdk`), which aligns with the selected Python-first implementation stack. This means the first slice can use the official SDK to build MCP-aware renderers and executor adapters without third-party dependencies.

### 10. MCP's security model aligns with but does not replace the contract's governance

MCP specifies:

- User consent required before tool invocation.
- Tool annotations are untrusted unless from trusted servers.
- Clients should validate tool results.
- Servers must validate inputs and implement access controls.

The taskos contract goes further:

- Policy-engine-backed pre-execution checks (OPA).
- Evidence capture and provenance.
- Recourse on failure.
- Independent verifier.

MCP provides the transport-level safety primitives. The taskos contract provides the governance layer on top. They are complementary, not overlapping.

## Proposed Schema Extension for MCP Awareness

### Enhanced permissions.tools

Current:

```json
{
  "permissions": {
    "tools": ["write", "shell(git status)", "shell(npm test)"]
  }
}
```

Proposed (backward-compatible):

```json
{
  "permissions": {
    "tools": [
      "write",
      {
        "name": "shell",
        "description": "Execute shell commands",
        "inputSchema": {
          "type": "object",
          "properties": {
            "command": {
              "type": "string",
              "pattern": "^(git status|npm test)$"
            }
          },
          "required": ["command"],
          "additionalProperties": false
        }
      }
    ]
  }
}
```

This allows both simple string shorthand (`"write"`) and rich MCP-compatible tool definitions (objects with `name` and optional `inputSchema`). The renderer resolves strings to their MCP equivalents during compilation.

### Enhanced execution.backend_targets

Current:

```json
{
  "execution": {
    "backend_targets": ["structured_llm", "copilot_cli"]
  }
}
```

Proposed:

```json
{
  "execution": {
    "backend_targets": [
      {
        "name": "structured_llm",
        "type": "mcp_server",
        "transport": "stdio",
        "config": {}
      },
      {
        "name": "copilot_cli",
        "type": "cli",
        "command": "gh copilot"
      }
    ]
  }
}
```

This preserves backward compatibility (strings resolve to default configs) while allowing MCP server metadata for backends that support it.

## Evidence Log

### MCP Specification Findings

- MCP tools use JSON-RPC 2.0 with `tools/list` for discovery and `tools/call` for invocation: <https://modelcontextprotocol.io/specification/2025-03-26/server/tools>
- Tool definitions include `name` (string), `description` (string), `inputSchema` (JSON Schema object), and `annotations` (optional behavioral hints): same source
- MCP supports two transports: stdio (local process) and Streamable HTTP (remote): <https://modelcontextprotocol.io/docs/learn/architecture>
- MCP lifecycle includes initialization with capability negotiation, operation, and shutdown: <https://modelcontextprotocol.io/specification/2025-03-26/basic/lifecycle>
- MCP Python SDK is Tier 1 (highest maturity): <https://modelcontextprotocol.io/docs/sdk>
- MCP security model requires user consent, input validation, output sanitization, and audit logging: <https://modelcontextprotocol.io/specification/2025-03-26/server/tools>
- MCP also defines Resources (context data) and Prompts (templates) as server primitives, not only Tools: <https://modelcontextprotocol.io/docs/learn/architecture>
- MCP latest version (2025-11-25) adds Tasks (experimental) for durable execution: <https://modelcontextprotocol.io/specification/2025-11-25>

### A2A Specification Findings

- A2A v1.0.0 released 2026-03-12: <https://github.com/a2aproject/A2A/blob/main/CHANGELOG.md>
- A2A uses JSON-RPC 2.0 over HTTP(S) with optional gRPC and HTTP+JSON/REST bindings: <https://a2a-protocol.org/latest/specification/>
- A2A TaskState enum: SUBMITTED, WORKING, INPUT_REQUIRED, AUTH_REQUIRED, COMPLETED, FAILED, CANCELED, REJECTED: same source
- A2A AgentCard includes name, description, version, capabilities, skills, securitySchemes, signatures: same source
- A2A AgentSkill includes id, name, description, tags, examples, inputModes, outputModes: same source
- A2A supports Agent Card signing via JWS (RFC 7515) with RFC 8785 canonicalization: same source
- A2A explicitly positions itself as complementary to MCP (Appendix B): same source
- A2A Python SDK available as `a2a-sdk` on PyPI: <https://github.com/a2aproject/A2A/blob/main/README.md>
- A2A treats agents as opaque; does not require sharing internal state, memory, or tools: same source
- A2A supports multi-turn interactions via contextId and taskId references: same source
- A2A's in-task authorization (AUTH_REQUIRED state) maps conceptually to taskos approval gates: same source

### Local Research Alignment

- The taskos contract already uses JSON Schema draft 2020-12, which is the same schema language MCP uses for `inputSchema`: [task-contract-studio-research.md](./task-contract-studio-research.md)
- The selected Python-first stack with Pydantic-v2 can generate and validate MCP-compatible JSON Schema natively: [implementation-stack-research.md](./implementation-stack-research.md)
- The Copilot CLI backend uses `--allow-tool` and `--deny-tool` flags that map to MCP tool names: [task-contract-studio-research.md](./task-contract-studio-research.md)
- The delegation theory research emphasizes privilege attenuation and transitive accountability, which MCP's tool-level permissions support but do not fully address: [delegation-theory-research.md](./delegation-theory-research.md)
- The shared architecture research places the contract as the seam between Studio and Runtime; MCP awareness belongs in the renderer (Studio side) and executor adapter (Runtime side): [shared-architecture-research.md](./shared-architecture-research.md)

## Discovered Research Topics

### Completed during this session

- MCP tool schema format and its overlap with the contract's permissions model
- MCP server/client/host architecture and its mapping to taskos components
- MCP Python SDK maturity and fit with selected stack
- A2A task lifecycle and its mapping to taskos runtime phases
- A2A AgentCard and its potential to strengthen trust_requirements
- A2A and MCP complementarity as stated by both specifications
- Specific contract schema changes needed for MCP awareness
- Specific contract schema changes needed for future A2A compatibility
- MCP experimental Tasks feature in latest specification

### Not completed (future research)

- How MCP's experimental Tasks feature (durable execution wrappers, 2025-11-25 spec) relates to the taskos runtime controller
- Whether MCP Resources could carry contract metadata and evidence artifacts
- How MCP Prompts could serve as contract-rendered instruction templates
- Detailed A2A AgentCard generation from taskos contract metadata
- Performance implications of MCP stdio vs Streamable HTTP for local execution
- Whether A2A extensions mechanism could carry taskos governance metadata

## Clarifying Questions

None. The research questions are fully answered by the available specification documents and local research context.

## Next Research Checklist

- [ ] Prototype an MCP server wrapper for the structured_llm backend and verify tool discovery works with the Python SDK
- [ ] Prototype a contract renderer that consumes `tools/list` output and filters against `permissions.tools`
- [ ] Evaluate MCP's experimental Tasks feature for alignment with the custom phase machine
- [ ] Define the exact JSON Schema for the enhanced `permissions.tools` array (union of string and object)
- [ ] Create a mapping table from Copilot CLI `--allow-tool` flag values to MCP tool names
- [ ] Evaluate whether A2A AgentCard generation should be added in slice two or deferred further
- [ ] Research MCP authorization patterns for remote MCP servers (relevant when moving beyond local execution)
