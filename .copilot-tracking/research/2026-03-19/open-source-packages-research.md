<!-- markdownlint-disable-file -->
---
title: Open-Source Packages Research
description: Research on whether Guidance and Guardrails should be considered for the current taskos workspace
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: reference
keywords:
  - guidance
  - guardrails
  - llm orchestration
  - validation
  - taskos
estimated_reading_time: 8
---

## Task Research: Open-Source Packages

Assess whether the open-source packages Guidance and Guardrails should be considered for the current workspace and likely problem space.

## Task Implementation Requests

* Evaluate Guidance from guidance-ai/guidance
* Evaluate Guardrails from guardrails-ai/guardrails
* Compare package fit, overlap, and trade-offs
* Recommend whether either package should be adopted, deferred, or rejected for the current task

## Scope and Success Criteria

* Scope: upstream package capabilities, maturity signals, integration model, and fit for the current workspace context
* Assumptions: the workspace does not yet expose a concrete application architecture; recommendations must therefore distinguish between general suitability and suitability for this repository today
* Success Criteria:
  * Establish what each package is for and how it is typically used
  * Identify the main technical trade-offs between them
  * Select one recommended approach for the current scenario, with evidence

## Outline

* Gather upstream package research and any repository context available
* Consolidate technical findings and maturity signals
* Evaluate alternatives and select a recommendation

## Potential Next Research

* Confirm whether constrained generation is a first-class requirement for contract authoring
  * Reasoning: Guidance is only compelling if grammar-constrained generation and structured rendering are central
  * Reference: .copilot-tracking/research/subagents/2026-03-19/guidance-research.md
* Confirm whether schema, policy, and typed validation are insufficient without an LLM-specific validation runtime
  * Reasoning: Guardrails should be additive, not foundational, unless semantic validators and reasking are required early
  * Reference: .copilot-tracking/research/subagents/2026-03-19/guardrails-research.md
* Revisit package adoption only after the first runtime slice proves one of these gaps in practice
  * Reasoning: the stack is now Python-first, but the current architecture still favors explicit schemas, policy, validators, and evidence before either package becomes essential
  * Reference: .copilot-tracking/research/2026-03-19/ai-delegation-framework-research.md

## Research Executed

### File Analysis

* .copilot-tracking/research/2026-03-19/ai-delegation-framework-research.md
  * The current repo direction is contract-first and governance-first, with explicit schema, policy, validation, evidence boundaries, a Python-first stack, and a custom runtime controller selected for the first slice
* .copilot-tracking/research/subagents/2026-03-19/workspace-fit-research.md
  * The workspace is still effectively research-only, but the broader research now resolves the first slice toward Python-first implementation rather than a TypeScript-first path
* .copilot-tracking/research/subagents/2026-03-19/guidance-research.md
  * Guidance is a Python DSL for constrained generation, templating, and schema-backed structured output
* .copilot-tracking/research/subagents/2026-03-19/guardrails-research.md
  * Guardrails is a Python-first LLM validation runtime that adds validators, correction strategies, and reasking

### Code Search Results

* workspace inventory
  * Only research artifacts are present under .copilot-tracking, with no package manifests, source code, tests, or build files yet
* architecture research
  * Existing research already recommends starting from shared schemas, a runtime controller, policy checks, and evidence capture rather than from an LLM framework dependency

### External Research

* Researcher Subagent: Guidance upstream repository and docs
  * Guidance has active maintenance, recent releases, and strong support for Python-native constrained generation and grammar control
    * Source: <https://github.com/guidance-ai/guidance>
* Researcher Subagent: Guardrails upstream repository and docs
  * Guardrails has active maintenance, broad validation features, and a larger operational surface through validators, Hub, and correction workflows
    * Source: <https://github.com/guardrails-ai/guardrails>

### Project Conventions

* Standards referenced: markdown.instructions.md, writing-style.instructions.md
* Instructions followed: create research artifacts only under .copilot-tracking/research, favor one recommended approach per scenario, and treat repo state as greenfield unless local evidence says otherwise

## Key Discoveries

### Project Structure

The repository is still a research workspace rather than an implementation repo. There are no source files, package manifests, test suites, schemas, CI definitions, or runtime assets yet. That means package choice is not an incremental dependency decision. It is an architectural commitment.

The stronger local signal comes from the existing architecture research: taskos is pointed toward a versioned contract package, a runtime controller, explicit policy checks, evidence capture, and typed validation boundaries. That direction argues for choosing the core seams first and layering specialized LLM packages later.

### Implementation Patterns

The comparison resolved into three distinct patterns:

* Guidance for constrained generation and schema-aware rendering inside a Python-controlled flow
* Guardrails for LLM output validation, semantic checks, correction strategies, and reasking
* Defer both until taskos selects its first runtime and proves that one of those capabilities is central rather than optional

Given the current repo direction, the third pattern is still the best fit. The present architecture now has a selected Python-first direction, but it still favors JSON Schema, policy evaluation, typed validation, explicit runtime control, and evidence capture as the foundation. Neither Guidance nor Guardrails should replace those seams.

### Complete Examples

```python
# Guidance fits when the core need is grammar-constrained generation.
from guidance import guidance, gen, json

@guidance
def render_contract(model, contract_schema):
  model += "Generate a contract that satisfies the schema exactly."
  model += json(name="contract", schema=contract_schema)
  return model


# Guardrails fits when the core need is validating and correcting LLM output.
from pydantic import BaseModel
from guardrails import Guard

class ContractResult(BaseModel):
  status: str
  summary: str

guard = Guard.for_pydantic(output_class=ContractResult)
# outcome = guard(model="gpt-4o", messages=[...])
```

### API and Schema Documentation

* Guidance centers on the `@guidance` decorator plus `gen`, `select`, and `json`, and is strongest for constrained generation rather than broad orchestration
* Guardrails centers on `Guard`, `AsyncGuard`, `Guard.for_pydantic(...)`, `guard.validate(...)`, and `guard(...)`, and is strongest for validation and correction around LLM outputs
* Existing taskos architecture research favors canonical contracts, explicit schemas, policy checks, and evidence manifests before adopting higher-level LLM frameworks

### Configuration Examples

```text
Selected dependency posture for taskos today:

1. Start with shared schemas, typed validators, and policy boundaries
2. Keep the first slice Python-first without binding to Guidance or Guardrails yet
3. Add Guidance only if contract authoring needs grammar-constrained generation
4. Add Guardrails only if schema plus policy plus typed validation proves insufficient
```

## Technical Scenarios

### Considering Guidance and Guardrails

Both packages were considered. They solve adjacent but different problems, and neither one is the right foundational dependency for the repository in its current state.

**Requirements:**

* Understand the role of each package
* Map each package to likely integration scenarios
* Recommend whether either package should be adopted now

**Preferred Approach:**

* Defer both packages as foundational choices even though taskos now selects Python for the first slice, because constrained generation and LLM-specific validation still remain optional rather than foundational

```text
No file changes outside .copilot-tracking/research
```

**Implementation Details:**

Guidance is the better candidate if the Python-first authoring side proves that reliable structured rendering, grammar constraints, or constrained text generation is a first-class primitive. It has the lower speculative adoption cost because its minimum surface area is narrower.

Guardrails is the better candidate if the Python-first runtime side proves it needs semantic validators, correction strategies, reasking, or policy-style checks on LLM outputs beyond plain schema validation. It has the higher speculative adoption cost because practical use often introduces CLI configuration, validator distribution, and additional dependency surface.

The current repo evidence does not justify either dependency as the starting point. The stronger path is:

* keep the foundation contract-first and runtime-agnostic
* implement shared schemas, runtime control flow, typed validation, and evidence capture first
* add Guidance later if constrained generation becomes essential
* add Guardrails later if LLM-specific validation proves necessary beyond schema and policy checks

```text
Decision triggers:

- Choose Guidance after the team answers yes to both of these:
  - The first runtime is Python
  - Contract authoring or renderer output needs grammar-constrained generation

- Choose Guardrails after the team answers yes to both of these:
  - The first runtime is Python
  - The runtime needs semantic LLM validation, correction, or reasking beyond typed validation
```

#### Considered Alternatives

* Adopt Guidance now
  * Rejected for now because Python alone does not justify the dependency, and constrained generation has not been proven to be a first-slice requirement
* Adopt Guardrails now
  * Rejected for now because Python alone does not justify the dependency, and the architecture research already points to schema, policy, typed validation, explicit runtime control, and evidence as the foundation
* Defer both and keep them as conditional follow-on dependencies
  * Selected because it preserves the repo's contract-first architecture and avoids prematurely binding the first slice to LLM-specific runtime dependencies before a concrete need appears
