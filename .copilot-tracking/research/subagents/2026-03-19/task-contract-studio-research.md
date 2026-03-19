<!-- markdownlint-disable-file -->
---
title: Task Contract Studio Research
description: Research on the minimal credible task contract schema, backend renderers, persistence boundaries, and format alternatives for the AI Delegation Framework Task Contract Studio track
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: overview
keywords:
  - ai delegation
  - task contracts
  - schema design
  - copilot cli
  - llm execution
estimated_reading_time: 10
---

## Research Scope

Primary document: `c:\Users\pbrynt\source\taskos\.copilot-tracking\research\2026-03-19\ai-delegation-framework-research.md`

Research focus: Project AI Delegation Framework, Task Contract Studio.

Research questions:

1. What is the minimal but credible task contract schema needed to turn a plain-English engineering task into a governed delegation unit?
2. Which fields should be required versus optional for intent, inputs, output schema, scope boundaries, permitted tools/actions, validation rules, recourse rules, evidence requirements, cost/runtime constraints, and execution topology?
3. How should the contract render into at least two execution backends, such as a generic LLM completions payload and a Copilot CLI instruction pack?
4. What storage or knowledge graph persistence boundary should be part of the hackathon scope versus deferred?
5. What alternatives exist for contract format, and which one is strongest for a hackathon deliverable?

## Research Status

Status: Complete

## Workspace Findings

* Main research brief exists and defines Task Contract Studio as one of two paired tracks.
* No repository implementation files or local researcher subagent instructions were found in the workspace snapshot.
* Fallback hve-core instructions were used for markdown authoring and research workflow.

## External Research Findings

* JSON Schema draft 2020-12 is the strongest canonical contract expression for a hackathon deliverable because it is standard, machine-validatable, language-agnostic, and already fits both storage and structured-output use cases.
* OpenAI Structured Outputs strongly favors a closed object model with `additionalProperties: false`, a root object, and all fields marked required in the output schema. Optionality must be emulated with nullable unions in the rendered backend schema.
* GitHub Copilot CLI has a real programmatic surface built around `copilot -p` and explicit `--allow-tool` and `--deny-tool` flags, which maps cleanly from a contract's permission boundary.
* A provenance model should be part of the design, but not a graph-first implementation. W3C PROV supports the core concepts needed for trust assessment: entities, activities, and agents involved in producing an artifact.
* A graph database is valuable when the primary question is relationship traversal across many runs, contracts, assets, and actors, but it is unnecessary for a first hackathon slice whose critical need is governed execution and evidence capture.
* CUE is a credible alternative because it merges types and values and supports composition well, but it adds toolchain and onboarding complexity that is hard to justify for a time-boxed hackathon.
* OpenAPI is strong for HTTP APIs, not for a general delegated engineering task contract. It can embed schemas and examples, but its core abstraction is an API surface, which is the wrong center of gravity for this problem.

## Evidence Log

* JSON Schema object modeling
  * Source: <https://json-schema.org/understanding-json-schema/reference/object>
  * Relevant findings:
    * `properties`, `required`, and `additionalProperties` provide the minimal controls needed to define a contract object and close it against undeclared fields.
    * `unevaluatedProperties` exists for more advanced composition, but it is not necessary for the hackathon baseline.
* JSON Schema getting started
  * Source: <https://json-schema.org/learn/getting-started-step-by-step>
  * Relevant findings:
    * `$schema`, `$id`, `title`, `description`, `type`, `properties`, and `required` are the standard starting points for a self-describing schema document.
* OpenAI Structured Outputs
  * Source: <https://developers.openai.com/api/docs/guides/structured-outputs>
  * Relevant findings:
    * Structured Outputs is preferred over JSON mode when schema adherence matters.
    * The root schema must be an object.
    * All fields must be required.
    * `additionalProperties: false` is mandatory for objects.
    * Some JSON Schema features are unsupported in strict mode, including `allOf`, `if`, `then`, and `else`.
    * Refusals are surfaced separately and must be handled explicitly.
* GitHub Copilot CLI concept docs
  * Source: <https://docs.github.com/en/copilot/concepts/agents/copilot-cli/about-copilot-cli>
  * Relevant findings:
    * Copilot CLI supports both interactive and programmatic execution.
    * Programmatic execution uses `copilot -p` or `--prompt`.
    * Tool approval can be constrained with `--allow-tool`, `--deny-tool`, and `--allow-all-tools`.
    * Trusted directory and automatic tool approval constraints are part of the real execution model.
* GitHub CLI manual entry for `gh copilot`
  * Source: <https://cli.github.com/manual/gh_copilot>
  * Relevant findings:
    * `gh copilot` is a preview wrapper that can run Copilot CLI and pass prompt and tool allowance arguments.
    * Example usage includes `gh copilot -p "Summarize this week's commits" --allow-tool 'shell(git)'`.
* W3C PROV overview
  * Source: <https://www.w3.org/TR/prov-overview/>
  * Relevant findings:
    * Provenance is information about entities, activities, and people involved in producing a thing, and is directly relevant to trustworthiness, reproducibility, versioning, derivation, and validation.
* Neo4j graph database overview
  * Source: <https://neo4j.com/developer/graph-database/>
  * Relevant findings:
    * Graph storage is strongest when deep traversal and hidden relationship discovery are first-order needs.
    * Relationship-heavy exploration is the reason to adopt a graph, not basic record storage.
* CUE introduction
  * Source: <https://cuelang.org/docs/introduction/>
  * Relevant findings:
    * CUE is a data validation language and inference engine with strong composition and generation properties.
    * Types and values unify into one model, which is elegant for constraint composition but requires specialized tooling.
* OpenAPI specification
  * Source: <https://spec.openapis.org/oas/latest.html>
  * Relevant findings:
    * OpenAPI is a standard interface description for HTTP APIs.
    * The document can be represented in JSON or YAML and embeds schema objects, examples, security requirements, and callbacks.
    * Its design center is API description, not arbitrary work delegation.

## Analysis by Question

### Minimal Credible Schema

The minimal but credible task contract is a closed JSON object that separates five concerns:

1. Contract identity and lifecycle metadata.
2. Intent and success definition.
3. Execution boundary and permissions.
4. Output and validation requirements.
5. Evidence, recourse, and budget controls.

The smallest credible shape is not a prompt wrapper. It must be executable, governable, and auditable. That means the contract needs enough structure to answer these questions before execution starts:

* What exactly is the agent being asked to accomplish?
* What inputs and assumptions is it allowed to rely on?
* What is in bounds and out of bounds?
* Which tools or side effects are permitted?
* What output shape must be produced?
* How will success or failure be validated?
* What should happen when validation fails or the task becomes unsafe?
* What evidence must be retained to justify the outcome?
* What runtime and cost budget applies?

Recommended canonical top-level sections:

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

This is minimal because each section maps to a distinct governance question. Removing any one of `scope`, `permissions`, `validation`, `recourse`, or `evidence` turns the artifact back into a task brief instead of a governed delegation unit.

### Required Versus Optional Fields

Recommended field split for the canonical contract:

| Section | Field | Required | Why |
| --- | --- | --- | --- |
| Identity | `contract_version` | Yes | Enables migration and compatibility checks |
| Identity | `contract_id` | Yes | Stable handle for storage, evidence, and replay |
| Identity | `title` | Yes | Human-readable summary |
| Intent | `intent.objective` | Yes | Core job to be completed |
| Intent | `intent.definition_of_done` | Yes | Prevents vague completion claims |
| Intent | `intent.priority` | No | Helpful for schedulers, not essential for one task |
| Intent | `intent.rationale` | No | Useful context, not required to execute |
| Inputs | `inputs.task_brief` | Yes | Canonical plain-English source task |
| Inputs | `inputs.artifacts` | No | Needed only when external files, URLs, or docs are relevant |
| Inputs | `inputs.assumptions` | No | Can be empty if none are predeclared |
| Outputs | `outputs.result_schema` | Yes | Makes output machine-checkable |
| Outputs | `outputs.deliverables` | Yes | Defines expected artifacts or messages |
| Outputs | `outputs.examples` | No | Useful for prompting and tests |
| Scope | `scope.in_bounds` | Yes | Positive boundary for allowed work |
| Scope | `scope.out_of_bounds` | Yes | Negative boundary for explicit exclusion |
| Scope | `scope.write_targets` | Yes | Prevents uncontrolled modification scope |
| Scope | `scope.read_targets` | No | Useful when read access itself should be constrained |
| Permissions | `permissions.tools` | Yes | Required for all executors |
| Permissions | `permissions.network` | Yes | Explicitly allow or deny external access |
| Permissions | `permissions.side_effects` | Yes | Declares whether code, git, or deployment mutations are allowed |
| Permissions | `permissions.human_approval` | No | Needed only if a gate exists |
| Validation | `validation.checks` | Yes | Defines success tests |
| Validation | `validation.fail_on` | Yes | Declares hard-stop conditions |
| Validation | `validation.retry_policy` | No | Useful but not mandatory if recourse is simple escalate-only |
| Recourse | `recourse.on_validation_failure` | Yes | Core fallback behavior |
| Recourse | `recourse.on_tool_denial` | Yes | Realistic operational path for bounded agents |
| Recourse | `recourse.on_ambiguity` | Yes | Forces escalation instead of silent guessing |
| Evidence | `evidence.requirements` | Yes | Defines the minimum evidence pack |
| Evidence | `evidence.retention` | No | Useful for production, not critical for hackathon |
| Budget | `budget.max_runtime_seconds` | Yes | Time guardrail |
| Budget | `budget.max_steps` | Yes | Prevents agent thrash |
| Budget | `budget.max_cost_usd` | No | Useful when token metering exists |
| Execution | `execution.backend_targets` | Yes | Enables rendering to more than one executor |
| Execution | `execution.topology` | Yes | Single-agent, staged, or supervisor-worker |
| Execution | `execution.interaction_mode` | No | Helpful if backend supports plan or ask modes |
| Metadata | `metadata.owner` | No | Useful governance metadata |
| Metadata | `metadata.tags` | No | Search and grouping aid |
| Metadata | `metadata.created_at` | Yes | Provenance and sorting |

Recommended topology enum for hackathon scope:

* `single_agent`
* `plan_then_execute`
* `supervisor_worker`

Recommended recourse enum values for first release:

* `retry_same_backend`
* `retry_with_tighter_constraints`
* `escalate_to_human`
* `downgrade_to_report_only`
* `abort`

Important renderer note:

The canonical contract may contain optional fields. The OpenAI backend renderer should normalize those fields into required fields whose values may be `null`, because strict structured outputs require all fields to be marked required.

### Backend Rendering

The contract should compile into backend-specific execution packs rather than be used directly as a raw prompt. The renderer is where backend quirks are absorbed.

Recommended backend abstraction:

* Canonical contract in JSON Schema shaped JSON.
* Backend renderer transforms canonical fields into executor-specific instructions, permission settings, and result schemas.
* Runtime adapter records execution evidence back into a common evidence model.

#### Backend 1: Generic LLM structured completion

Recommended rendering approach:

* `intent`, `scope`, `permissions`, `validation`, `evidence`, and `budget` become system instructions.
* `inputs.task_brief` and task artifacts become user content.
* `outputs.result_schema` becomes the `json_schema` response format when supported.
* Contract optional fields are expanded to nullable required fields in the rendered response schema.
* Unsupported schema constructs are flattened out of the strict output schema.

Recommended payload shape:

```json
{
  "model": "gpt-4o-2024-08-06",
  "input": [
    {
      "role": "system",
      "content": "You are executing a governed engineering delegation contract. Objective: update the failing CI workflow. Definition of done: workflow passes lint and unit tests. In bounds: .github/workflows, scripts/ci. Out of bounds: app source code, deployment configs. Allowed tools: read files, edit files, shell(git status), shell(npm test). Denied tools: network, shell(rm), shell(git push). If ambiguity remains after local inspection, return escalation_required. Produce only the contract result schema."
    },
    {
      "role": "user",
      "content": "Task brief: Fix the CI workflow so pull requests run lint and unit tests successfully. Artifacts: repository root, current workflow YAML, package.json scripts."
    }
  ],
  "text": {
    "format": {
      "type": "json_schema",
      "strict": true,
      "name": "task_contract_result",
      "schema": {
        "type": "object",
        "properties": {
          "status": {
            "type": "string",
            "enum": ["completed", "failed", "escalation_required"]
          },
          "summary": {
            "type": "string"
          },
          "changed_files": {
            "type": "array",
            "items": { "type": "string" }
          },
          "validation_results": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "name": { "type": "string" },
                "passed": { "type": "boolean" },
                "details": { "type": ["string", "null"] }
              },
              "required": ["name", "passed", "details"],
              "additionalProperties": false
            }
          },
          "evidence": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "kind": { "type": "string" },
                "ref": { "type": "string" }
              },
              "required": ["kind", "ref"],
              "additionalProperties": false
            }
          }
        },
        "required": ["status", "summary", "changed_files", "validation_results", "evidence"],
        "additionalProperties": false
      }
    }
  }
}
```

#### Backend 2: Copilot CLI instruction pack

Recommended rendering approach:

* Convert the contract into a prompt string or prompt file for `copilot -p`.
* Convert `permissions.tools` into `--allow-tool` and `--deny-tool` flags.
* Convert write permission into `--allow-tool='write'` only when the contract allows edits.
* Convert destructive-tool denials into explicit deny flags even if broad allow flags exist.
* Add preflight metadata for trusted directory, working directory, and whether the session is expected to be non-interactive.

Recommended instruction pack shape:

```json
{
  "backend": "copilot_cli",
  "cwd": ".",
  "programmatic": true,
  "trusted_directory_required": true,
  "args": [
    "-p",
    "Execute this governed task contract. Objective: fix CI workflow. Definition of done: lint and unit tests pass. In bounds: .github/workflows, scripts/ci. Out of bounds: app source, deployment configs. Allowed tools: write, shell(git status), shell(npm test). Denied tools: shell(rm), shell(git push), network. If blocked or ambiguous, stop and explain the blocker with evidence. After changes, report changed files and validation results.",
    "--allow-tool=write",
    "--allow-tool=shell(git status)",
    "--allow-tool=shell(npm test)",
    "--deny-tool=shell(rm)",
    "--deny-tool=shell(git push)"
  ],
  "expected_outputs": {
    "summary": true,
    "changed_files": true,
    "validation_results": true,
    "evidence": true
  }
}
```

Equivalent invocation example:

```bash
copilot -p "Execute this governed task contract. Objective: fix CI workflow. Definition of done: lint and unit tests pass. In bounds: .github/workflows, scripts/ci. Out of bounds: app source, deployment configs. Allowed tools: write, shell(git status), shell(npm test). Denied tools: shell(rm), shell(git push), network. If blocked or ambiguous, stop and explain the blocker with evidence. After changes, report changed files and validation results." --allow-tool='write' --allow-tool='shell(git status)' --allow-tool='shell(npm test)' --deny-tool='shell(rm)' --deny-tool='shell(git push)'
```

Important distinction:

The Copilot CLI backend is not schema-constrained in the same way as OpenAI Structured Outputs. For that backend, the contract should enforce structure by:

* constraining tool permissions,
* requiring a result template in the prompt,
* post-validating the response into the canonical result schema,
* escalating when parsing or validation fails.

### Persistence Boundary

Recommendation:

Hackathon scope should stop at an append-only contract and run record store with evidence manifests and lightweight provenance links. A graph or knowledge graph should be deferred.

In scope for hackathon:

* Store canonical contracts as JSON documents.
* Store execution attempts as run records keyed by `contract_id` and `run_id`.
* Store evidence manifests with references to logs, file diffs, validation outputs, and human decisions.
* Store provenance links in a graph-friendly but database-neutral shape:
  * `contract generated run`
  * `run used artifact`
  * `run produced artifact`
  * `run triggered validation`
  * `run escalated_to human`
* Use a simple persistence layer such as SQLite, Postgres, or even file-backed JSONL for the demo.

Deferred beyond hackathon:

* Graph-native persistence such as Neo4j.
* Knowledge graph semantics across contracts, code assets, incidents, people, and policies.
* Semantic or vector retrieval across evidence packs.
* Cross-run lineage analytics, blast radius analysis, and portfolio-level policy reasoning.

Why this boundary is correct:

* The primary demo risk is not storage sophistication. It is showing that a plain-English task can become bounded, executable, validated, and auditable.
* PROV concepts should shape the data model now, but PROV-O or RDF export can come later.
* A graph database becomes compelling when users need relationship-first queries such as “show me every contract that modified files later implicated in a failed deploy” or “trace every artifact derived from this task.” That is valuable, but it is not the first demo hurdle.

Recommended persistence model now:

* Canonical JSON documents plus relational indexes.
* Evidence references, not heavy evidence blobs, in the primary store.
* Stable IDs and typed edges so later graph materialization is straightforward.

### Format Alternatives

Decisive recommendation: use JSON as the canonical contract format, validate it with JSON Schema draft 2020-12, and optionally offer YAML as an authoring convenience that compiles to canonical JSON.

Alternative comparison:

| Format | Strengths | Weaknesses | Verdict |
| --- | --- | --- | --- |
| JSON plus JSON Schema | Standard, portable, excellent validator support, ideal for APIs and storage, maps directly to structured outputs | More verbose for humans than YAML | Best hackathon choice |
| YAML authoring plus JSON canonicalization | Better authoring ergonomics, same schema model underneath | YAML ambiguity and parser differences, easier to introduce subtle typing issues | Good secondary authoring layer, not canonical storage |
| CUE | Strong constraint composition, generation, and validation story | Added toolchain, smaller team familiarity, harder demo explainability | Strong technical alternative, weaker hackathon choice |
| OpenAPI-based contract | Reuses schemas, examples, security concepts | Centers HTTP operations rather than delegated work units, adds irrelevant surface area | Not recommended |
| Graph-native or RDF-first contract | Excellent for lineage and semantics | Heavy upfront modeling and weak fit for first execution demo | Defer |

Why JSON plus JSON Schema wins:

* It gives a canonical object model, validator support, and compatibility with language SDKs.
* It aligns with OpenAI Structured Outputs instead of fighting them.
* It is simple to store, diff, and version.
* It lets Task Contract Studio focus on authoring and governance, not building a novel compiler or ontology stack.

## Preliminary Recommendation

Build Task Contract Studio around a canonical JSON contract validated by JSON Schema draft 2020-12.

Design principles:

* Keep the contract closed and explicit.
* Treat permissions and recourse as first-class data, not prompt prose.
* Compile to executor-specific instruction packs rather than baking executor details into the canonical model.
* Keep persistence document-first with graph-friendly IDs and provenance edges.
* Use YAML only as a human authoring surface, never as the source of truth.

Selected contract shape:

* Canonical storage format: JSON.
* Validation format: JSON Schema draft 2020-12.
* Backend renderers in hackathon scope:
  * OpenAI structured completion pack.
  * Copilot CLI instruction pack.
* Persistence in hackathon scope:
  * contract store
  * run store
  * evidence manifest store
  * provenance-lite edges
* Deferred:
  * graph database
  * full knowledge graph
  * semantic retrieval
  * advanced policy inference

## Examples

```json
{
  "contract_version": "0.1.0",
  "contract_id": "tc_fix_ci_workflow_001",
  "title": "Fix failing CI workflow for pull requests",
  "intent": {
    "objective": "Repair the repository CI workflow so pull requests run lint and unit tests successfully.",
    "definition_of_done": [
      "Workflow definition is updated in allowed paths",
      "Lint command executes successfully",
      "Unit tests execute successfully",
      "Result includes changed files, validation outcomes, and evidence references"
    ],
    "rationale": "Current delegation must be bounded to CI assets only.",
    "priority": "high"
  },
  "inputs": {
    "task_brief": "Fix the CI workflow so PRs run lint and unit tests successfully.",
    "artifacts": [
      { "kind": "path", "ref": ".github/workflows/ci.yml" },
      { "kind": "path", "ref": "package.json" }
    ],
    "assumptions": [
      "Existing npm scripts are the authoritative lint and test entrypoints"
    ]
  },
  "outputs": {
    "deliverables": [
      "updated workflow file",
      "execution summary",
      "validation results",
      "evidence manifest"
    ],
    "result_schema": {
      "$schema": "https://json-schema.org/draft/2020-12/schema",
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "enum": ["completed", "failed", "escalation_required"]
        },
        "summary": { "type": "string" },
        "changed_files": {
          "type": "array",
          "items": { "type": "string" }
        },
        "validation_results": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "name": { "type": "string" },
              "passed": { "type": "boolean" },
              "details": { "type": ["string", "null"] }
            },
            "required": ["name", "passed", "details"],
            "additionalProperties": false
          }
        },
        "evidence": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "kind": { "type": "string" },
              "ref": { "type": "string" }
            },
            "required": ["kind", "ref"],
            "additionalProperties": false
          }
        }
      },
      "required": ["status", "summary", "changed_files", "validation_results", "evidence"],
      "additionalProperties": false
    }
  },
  "scope": {
    "in_bounds": [
      "Inspect current workflow and package scripts",
      "Edit CI workflow files",
      "Run local lint and unit tests"
    ],
    "out_of_bounds": [
      "Modify application source code",
      "Change deployment infrastructure",
      "Push to remote branches"
    ],
    "write_targets": [
      ".github/workflows/**"
    ],
    "read_targets": [
      ".",
      "package.json"
    ]
  },
  "permissions": {
    "tools": [
      "read",
      "write",
      "shell(git status)",
      "shell(npm test)",
      "shell(npm run lint)"
    ],
    "network": "deny",
    "side_effects": {
      "file_write": true,
      "git_commit": false,
      "git_push": false,
      "deploy": false
    },
    "human_approval": {
      "required_for": [
        "any new tool outside allow list",
        "any write outside allowed paths"
      ]
    }
  },
  "validation": {
    "checks": [
      "npm run lint",
      "npm test"
    ],
    "fail_on": [
      "command_failure",
      "write_outside_scope",
      "output_schema_violation"
    ]
  },
  "recourse": {
    "on_validation_failure": "retry_with_tighter_constraints",
    "on_tool_denial": "escalate_to_human",
    "on_ambiguity": "escalate_to_human"
  },
  "evidence": {
    "requirements": [
      "list of changed files",
      "validation command outputs",
      "reason for any escalation"
    ]
  },
  "budget": {
    "max_runtime_seconds": 900,
    "max_steps": 20,
    "max_cost_usd": 0.5
  },
  "execution": {
    "backend_targets": ["openai_structured", "copilot_cli"],
    "topology": "single_agent",
    "interaction_mode": "programmatic"
  },
  "metadata": {
    "owner": "hackathon-team",
    "tags": ["ci", "workflow", "governed-delegation"],
    "created_at": "2026-03-19T00:00:00Z"
  }
}
```

## Pitfalls and Open Questions

Pitfalls:

* Treating the contract as prompt text instead of a typed governance object will cause backend drift and weak validation.
* Using advanced JSON Schema composition in the canonical result schema can break strict OpenAI Structured Outputs rendering.
* Failing to close objects with `additionalProperties: false` weakens safety and makes output drift harder to detect.
* Modeling permissions too coarsely, such as a single `allow_all_tools` boolean, undermines the main point of governed delegation.
* Letting optional fields disappear entirely in one backend but not another will create inconsistent replay and audit behavior.
* Building graph persistence first will consume time without improving the core demo.
* Using OpenAPI as the primary contract format will bias the design toward HTTP endpoints instead of delegated tasks.

Open questions that could be deferred:

* Should the canonical contract include reusable policy bundles, or should policy expansion happen before persistence?
* Should execution topology support multi-agent fan-out in the first demo, or should that remain a renderer concern until a later phase?
* Should evidence retention policies be encoded now, or added when the runtime project integrates persistent storage?

## Next Research

* Define the paired runtime evidence pack schema so Task Contract Studio and the Assurance, Evidence, and Recourse Runtime share a stable handoff contract.
* Specify the canonical execution result schema and escalation event schema in the same style as the task contract.
* Decide whether YAML authoring should be included in the hackathon UX or deferred until after the canonical JSON path is working.