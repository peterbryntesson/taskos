---
title: Guidance Package Research
description: Evidence-backed assessment of the guidance-ai/guidance package for potential use in the taskos workspace
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: overview
keywords:
  - guidance
  - llm orchestration
  - constrained generation
  - structured outputs
  - prompt templating
estimated_reading_time: 10
---

## Research Scope

Research target: <https://github.com/guidance-ai/guidance>

Requested focus:

* Package purpose
* Primary APIs
* Supported models and providers
* Language and runtime requirements
* Maintenance and activity signals visible from the repository and docs
* Typical integration patterns
* Strengths and limitations
* When it is a good fit or a poor fit
* Whether it appears suitable for a generic workspace that may need LLM orchestration, constrained generation, templating, or structured outputs

## Research Questions

1. What problem does Guidance primarily solve?
2. Which public APIs appear current and central versus legacy or stale?
3. Which model backends are clearly supported today?
4. What runtime and packaging assumptions would taskos inherit?
5. How actively maintained does the project appear to be?
6. Where does Guidance look strong compared with plain prompt chaining?
7. Where would Guidance be a poor fit for a generic workspace?

## Research Log

* Loaded markdown authoring and writing-style instructions from the hve-core fallback location
* Loaded the fallback researcher-subagent instructions from the hve-core agent directory because the workspace does not contain `.github/agents/**/researcher-subagent.agent.md`
* Reviewed existing subagent research files in `.copilot-tracking/research/subagents/2026-03-19/` to match local reporting style
* Collected repository evidence from the GitHub repo page, commits page, releases page, README, docs index, API reference, `pyproject.toml`, `CONTRIBUTING.md`, public model exports, tests, and experimental backend modules

## Research Status

Status: Complete

## Verified Findings

### Purpose And Core Value

Guidance is best understood as a Python DSL and runtime for constrained LLM programming, not as a generic agent framework.

The repository README describes it as “an efficient programming paradigm for steering language models” and emphasizes three core ideas:

* Structure outputs more reliably than plain prompting
* Constrain generation with regexes and context-free grammars
* Interleave control flow, tool use, and generation in one continuous program

Evidence:

* README overview: <https://github.com/guidance-ai/guidance/blob/main/README.md#L11-L25>
* Docs index summary: <https://github.com/guidance-ai/guidance/blob/main/docs/index.rst#L1-L26>

That means Guidance is strongest when you need the model to produce text that must satisfy a grammar, list of choices, or JSON schema while staying inside a Python-controlled flow. It is not primarily trying to provide memory stores, workflow state machines, multi-agent routing, long-lived job orchestration, or broad application integration patterns out of the box.

### Primary APIs That Look Current

The current public API surface is split between top-level DSL functions and model adapters.

Current top-level functions and context blocks include:

* `guidance` decorator for reusable Guidance functions
* `gen` for generation segments
* `select` for constrained choices
* `json` for JSON or schema-constrained output
* `system`, `user`, and `assistant` role blocks
* `regex`, `lark`, `capture`, `optional`, `one_or_more`, `zero_or_more`, `image`, `audio`, and related helpers

Evidence:

* Top-level callable module and decorator exposure: <https://github.com/guidance-ai/guidance/blob/main/guidance/__init__.py#L0-L28>
* Public library exports: <https://github.com/guidance-ai/guidance/blob/main/guidance/library/__init__.py#L0-L34>
* API reference entries: <https://github.com/guidance-ai/guidance/blob/main/docs/api.rst#L0-L50>

The most important generation primitives are:

* `gen(...)` for constrained or unconstrained generation, including stop strings, stop regexes, suffixes, and tool calls
* `select(...)` for forcing one option from a finite set
* `json(...)` for generating valid JSON from a schema, Pydantic model, or `TypeAdapter`

Evidence:

* `gen` implementation and docstring: <https://github.com/guidance-ai/guidance/blob/main/guidance/library/_gen.py#L29-L155>
* Grammar-level `gen` and `select`: <https://github.com/guidance-ai/guidance/blob/main/guidance/_grammar.py#L0-L86>
* `json` API and accepted schema types: <https://github.com/guidance-ai/guidance/blob/main/guidance/library/_json.py#L0-L134>

Reusable composition is built around the `@guidance` decorator, which lets you package prompting logic and control flow into Python functions.

Evidence:

* README reusable function examples: <https://github.com/guidance-ai/guidance/blob/main/README.md#L184-L323>

There is also a lower-level experimental engine API:

* `Engine.chat_completion()`
* `Engine.chat_completion_streaming()`

Evidence:

* Experimental engine chat completion API: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/_engine/_engine.py#L661-L707>
* 0.3.0 release notes: <https://github.com/guidance-ai/guidance/releases/tag/0.3.0>

### Supported Models And Providers Today

The current stable public model exports are narrower than some older documentation suggests.

Current public `guidance.models` exports are:

* `Model`
* `Mock`
* `LlamaCpp`
* `Transformers`
* `OnnxRuntimeGenAI`
* `OpenAI`
* `create_azure_openai_model()`
* `create_azure_aifoundry_model()`
* `experimental`

Evidence:

* Current exported models: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/__init__.py#L0-L20>

Backends that look clearly supported and exercised in current code and tests:

* Hugging Face `transformers`
* `llama-cpp-python`
* OpenAI Chat API
* Azure OpenAI
* Azure AI Inference / AI Foundry
* ONNX Runtime GenAI

Evidence:

* README install statement listing several backends: <https://github.com/guidance-ai/guidance/blob/main/README.md#L17-L24>
* `Transformers` model implementation: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/_transformers.py#L599-L612>
* `LlamaCpp` implementation: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/_llama_cpp.py#L238-L268>
* `OpenAI` implementation: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/_openai.py#L44-L72>
* Azure OpenAI factory: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/_azureai.py#L91-L155>
* Azure AI Foundry factory: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/_azureai.py#L229-L276>
* ONNX Runtime GenAI implementation: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/_onnxruntime.py#L0-L175>
* Azure credentialed tests: <https://github.com/guidance-ai/guidance/blob/main/tests/need_credentials/test_azureai_openai.py#L0-L139>
* OpenAI credentialed tests: <https://github.com/guidance-ai/guidance/blob/main/tests/need_credentials/test_openai.py#L0-L87>

Experimental backends also exist:

* `LiteLLM`
* `VLLMModel`
* `SglangModel`

Evidence:

* Experimental exports: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/experimental/__init__.py#L0-L5>

The experimental LiteLLM path can route to endpoint types:

* `openai`
* `azure_ai`
* `azure`
* `gemini`
* `anthropic`
* `xai`
* `hosted_vllm`
* `groq`
* `mistral`

Evidence:

* LiteLLM supported endpoint types: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/experimental/_litellm.py#L62-L105>

Important caveat: the docs API reference still lists older classes such as `Anthropic`, `Cohere`, `GoogleAI`, and `VertexAI`, but the current codebase places many of those under `guidance/models/broken_models` with an explicit note that they “cannot and should not be imported from this repository.” That is a real documentation drift signal.

Evidence:

* Outdated API reference entries: <https://github.com/guidance-ai/guidance/blob/main/docs/api.rst#L28-L50>
* Broken models notice: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/broken_models/README.MD#L0-L1>

### Language And Runtime Requirements

Guidance is a Python package and assumes a Python application environment.

Current packaging requirements:

* Requires Python `>=3.10`
* Core dependencies include `jinja2`, `numpy`, `pydantic>=2`, `requests`, `psutil`, `guidance-stitch==0.1.5`, and `llguidance==1.6.1`
* Optional extras cover `openai`, `azure-ai-inference`, `llama-cpp-python`, `transformers`, and `onnxruntime-genai`

Evidence:

* Packaging and dependencies: <https://raw.githubusercontent.com/guidance-ai/guidance/main/pyproject.toml>

Recent release notes also state:

* Python 3.14 support was added in 0.3.1
* Python 3.9 support was dropped in 0.3.1

Evidence:

* 0.3.1 release notes: <https://github.com/guidance-ai/guidance/releases/tag/0.3.1>

Developer guidance currently uses Python 3.12 for local setup.

Evidence:

* Contributing setup: <https://github.com/guidance-ai/guidance/blob/main/CONTRIBUTING.md#L10-L29>

Notebook UX is a first-class concern. The package includes the `guidance-stitch` widget dependency and separate stitch package assets for Jupyter Notebook and JupyterLab. That is useful if taskos wants notebook visualization, but it is extra surface area if taskos is a headless service or non-Python app.

Evidence:

* Pinned stitch dependency: <https://raw.githubusercontent.com/guidance-ai/guidance/main/pyproject.toml>
* Renderer stitch integration: <https://github.com/guidance-ai/guidance/blob/main/guidance/visual/_renderer.py#L41-L96>
* Stitch package README: <https://github.com/guidance-ai/guidance/blob/main/packages/python/stitch/README.md#L3-L74>

### Maintenance And Activity Signals

The project appears actively maintained as of March 2026.

Strong activity signals:

* Latest release `0.3.2` was published about 10 hours ago
* Main branch shows commits within the last day for version bump, docs, and build updates
* The repo page shows roughly `21.4k` stars, `1.2k` forks, `1.1k` dependents, `84` contributors, and open Issues and PRs that indicate active ongoing work rather than abandonment
* Recent releases cover substantive changes, including new backends, monitor-guided inference, performance work, and documentation

Evidence:

* Repo page signals: <https://github.com/guidance-ai/guidance>
* Releases page: <https://github.com/guidance-ai/guidance/releases>
* Commits page: <https://github.com/guidance-ai/guidance/commits/main>

There are also healthy engineering signals:

* Large test tree covering unit, model integration, model-specific, credentialed endpoint tests, and notebook tests
* Recent fixes for ONNX Runtime GenAI, vLLM compatibility, notebook issues, and Python version compatibility

Evidence:

* Test organization: <https://github.com/guidance-ai/guidance/blob/main/tests/ReadMe.md#L2-L24>
* Notebook tests: <https://github.com/guidance-ai/guidance/blob/main/tests/notebooks/test_notebooks.py#L0-L88>
* Recent releases and commits: <https://github.com/guidance-ai/guidance/releases/tag/0.3.2> and <https://github.com/guidance-ai/guidance/commits/main>

The main caution is not inactivity. It is churn. The project is moving quickly and some docs still lag current exports and provider status.

### Typical Integration Patterns

The repository shows several recurring usage patterns.

#### Pattern 1: Chat-style prompting with explicit role blocks

This is the base pattern for most usage:

* Initialize a model adapter
* Build prompt state with `system`, `user`, and `assistant`
* Use `gen` or `json` inside the assistant block

Evidence:

* README basic chat example: <https://github.com/guidance-ai/guidance/blob/main/README.md#L28-L56>
* OpenAI example notebook: <https://github.com/guidance-ai/guidance/blob/main/notebooks/api_examples/models/OpenAI.ipynb#L0-L35>

#### Pattern 2: Constrained text generation

Use `gen(regex=...)` or `select(...)` when the output must fit a pattern or finite choice set.

Evidence:

* README regex and select examples: <https://github.com/guidance-ai/guidance/blob/main/README.md#L83-L138>
* Regex tutorial notebook: <https://guidance.readthedocs.io/en/latest/example_notebooks/tutorials/regex_constraints.html>

#### Pattern 3: Structured outputs through JSON schemas or Pydantic

This is one of Guidance’s clearest strengths.

* Generate valid JSON with `guidance.json(...)`
* Pass a JSON schema, a Pydantic model, or a `TypeAdapter`
* Capture the output and parse or validate it in Python

Evidence:

* README JSON example: <https://github.com/guidance-ai/guidance/blob/main/README.md#L376-L407>
* `guidance.json` implementation: <https://github.com/guidance-ai/guidance/blob/main/guidance/library/_json.py#L0-L134>
* Integration JSON usage test: <https://github.com/guidance-ai/guidance/blob/main/tests/model_integration/library/test_json.py#L5-L44>

#### Pattern 4: Reusable prompt components as Python functions

The `@guidance` decorator lets you factor prompting logic into composable Python functions, either stateful or stateless.

Evidence:

* README custom Guidance functions: <https://github.com/guidance-ai/guidance/blob/main/README.md#L184-L323>

#### Pattern 5: Tool use and looped reasoning

The repo includes tool use, ReAct, and RAG examples where Guidance combines prompting, action selection, tool execution, and response synthesis.

Evidence:

* ReAct notebook overview: <https://github.com/guidance-ai/guidance/blob/main/notebooks/art_of_prompt_design/react.ipynb#L0-L19>
* ReAct using `gen(..., tools=[...])`: <https://github.com/guidance-ai/guidance/blob/main/notebooks/art_of_prompt_design/react.ipynb#L105-L171>
* Stateful ReAct loop: <https://github.com/guidance-ai/guidance/blob/main/notebooks/art_of_prompt_design/react.ipynb#L191-L231>
* RAG loop example: <https://github.com/guidance-ai/guidance/blob/main/notebooks/art_of_prompt_design/rag.ipynb#L477-L494>

### Strengths

Guidance has several clear strengths for the taskos problem space.

#### Strong constrained generation story

This is the strongest part of the package.

* Regex constraints
* Finite-choice selection
* CFG and grammar support
* JSON-schema-driven outputs
* Explicit parse validation and unsatisfiable schema detection in many cases

Evidence:

* README constraints summary: <https://github.com/guidance-ai/guidance/blob/main/README.md#L83-L138>
* `guidance.json` validation path: <https://github.com/guidance-ai/guidance/blob/main/guidance/library/_json.py#L104-L132>
* Unsatisfiable schema tests: <https://github.com/guidance-ai/guidance/blob/main/tests/unit/library/json/test_json.py#L721-L735> and <https://github.com/guidance-ai/guidance/blob/main/tests/unit/library/json/test_json.py#L79-L94>

#### Pydantic-friendly structured output API

For Python services that already use Pydantic, the `json()` interface is ergonomic and practical.

Evidence:

* Pydantic schema conversion: <https://github.com/guidance-ai/guidance/blob/main/guidance/library/_pydantic.py#L25-L31>
* README Pydantic JSON example: <https://github.com/guidance-ai/guidance/blob/main/README.md#L376-L407>

#### Better fit than plain prompt chaining for deterministic surface forms

Guidance directly addresses surface-form control. That matters when you need outputs that are parseable without retry loops.

It also exposes token savings and fast-forward behavior, which means constraints are not just correctness features. They can improve generation efficiency for local engines.

Evidence:

* README fast-forward explanation: <https://github.com/guidance-ai/guidance/blob/main/README.md#L323-L375>
* Token savings integration test: <https://github.com/guidance-ai/guidance/blob/main/tests/model_integration/library/test_gen.py#L74-L94>
* JSON usage metrics test: <https://github.com/guidance-ai/guidance/blob/main/tests/model_integration/library/test_json.py#L19-L44>

#### Works across both local and remote backends

That is useful if taskos may need to swap between local models and hosted APIs.

Evidence:

* Public model exports and experimental models: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/__init__.py#L0-L20> and <https://github.com/guidance-ai/guidance/blob/main/guidance/models/experimental/__init__.py#L0-L5>

### Limitations And Risks

#### It is Python-first and not workspace-generic by default

If taskos is intended to be language-neutral, JavaScript-first, or editor-extension-centric, Guidance is not a natural foundation. The public programming model assumes Python objects, Pydantic, and Python execution flow.

Evidence:

* Python package metadata: <https://raw.githubusercontent.com/guidance-ai/guidance/main/pyproject.toml>

#### Provider support is uneven

Support varies significantly by backend.

Examples:

* OpenAI regex constraints are not supported in the current OpenAI interpreter
* OpenAI models require active role blocks and assistant-only generation
* LiteLLM grammar support is only implemented for `hosted_vllm`
* LiteLLM JSON support is explicitly blocked for `azure_ai`, and some older OpenAI models reject JSON schema mode there
* Some tooling and ReAct notebook tests are skipped because tool calling is unstable

Evidence:

* OpenAI regex unsupported: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/_openai_base.py#L592-L617>
* OpenAI role restrictions: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/_openai_base.py#L294-L311>
* LiteLLM grammar limitation: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/experimental/_litellm.py#L201-L207>
* LiteLLM JSON limitation: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/experimental/_litellm.py#L171-L192>
* Notebook tests mark tool calling unstable: <https://github.com/guidance-ai/guidance/blob/main/tests/notebooks/test_notebooks.py#L62-L88>

#### Documentation drift is real

The docs API reference names providers that are no longer part of the active exported model API. The codebase itself says some of those implementations are only kept as reference documentation during migration.

That means an adoption effort will need to trust current code and tests more than older docs.

Evidence:

* API reference lists legacy providers: <https://github.com/guidance-ai/guidance/blob/main/docs/api.rst#L28-L50>
* Broken model notice: <https://github.com/guidance-ai/guidance/blob/main/guidance/models/broken_models/README.MD#L0-L1>

#### It is not a complete orchestration framework

Guidance can express loops, tool calls, and structured generation, but the repo does not present built-in solutions for:

* Durable workflow state
* Distributed task queues
* Agent memory stores
* Multi-tenant policy enforcement
* Human approval workflows
* Observability pipelines beyond local usage metrics and notebook visualization

Those concerns would still need application code or companion frameworks.

Evidence:

* Package/docs focus on prompting, APIs, examples, and model adapters rather than orchestration services: <https://guidance.readthedocs.io/en/latest/>

#### Some examples are explicitly works in progress or older style

The RAG notebook calls itself “a work in progress.” Some older notebook patterns also predate the current public API style.

Evidence:

* RAG notebook note: <https://github.com/guidance-ai/guidance/blob/main/notebooks/art_of_prompt_design/rag.ipynb#L0-L32>

### Fit Assessment For Taskos

#### Good fit when taskos needs

Guidance looks suitable if taskos is a Python-oriented workspace that needs any of the following:

* Reliable constrained generation rather than best-effort prompting
* Structured outputs from Pydantic or JSON Schema
* Prompt templating with explicit control flow in code
* LLM programs that mix generation and deterministic control in one place
* Local or hybrid model experimentation with grammar-aware decoding

Why:

* The package is strongest exactly where taskos may care about constrained generation, templating, and structured outputs
* It provides a cleaner programming model than hand-written prompt strings plus fragile parsing
* It can support both local and API models, which is valuable for experimentation and fallback paths

#### Poor fit when taskos needs

Guidance looks like a weak primary choice if taskos needs any of the following as its central problem:

* Cross-language SDK support, especially TypeScript-first development
* General agent orchestration with durable execution, retries, routing, approvals, or workflow graphs
* A stable, provider-uniform abstraction over every major hosted model API
* Turnkey multi-agent memory, planning, and evaluation infrastructure

In that case, Guidance would be better used as a specialized constrained-decoding layer inside a broader architecture, not as the architecture itself.

### Overall Recommendation

Recommendation: promising but specialized.

For a generic workspace, Guidance is not the best default if “generic” means broad LLM orchestration across languages, providers, and workflow concerns.

For a Python-heavy workspace that specifically values constrained generation, prompt templating, and structured outputs, Guidance looks strong and technically credible. It appears actively maintained, has meaningful test coverage, and is a better fit for schema-constrained output than plain prompt chaining.

The main adoption caution is backend inconsistency and documentation drift. Current code and tests indicate that some provider support is experimental or partial, and some older docs overstate what is currently first-class.

My practical conclusion for taskos is this:

* Use Guidance if the near-term priority is Python-based constrained generation and structured outputs
* Do not choose Guidance as the sole foundation if taskos needs broad agent orchestration or a language-agnostic platform layer
* If adopted, start with `Transformers`, `LlamaCpp`, `OpenAI`, Azure factories, or `OnnxRuntimeGenAI`, and avoid depending on legacy provider docs or experimental backends until taskos validates them directly

## Evidence Summary

Primary repository and docs:

* <https://github.com/guidance-ai/guidance>
* <https://guidance.readthedocs.io/en/latest/>

Current packaging and exports:

* <https://raw.githubusercontent.com/guidance-ai/guidance/main/pyproject.toml>
* <https://github.com/guidance-ai/guidance/blob/main/guidance/models/__init__.py#L0-L20>
* <https://github.com/guidance-ai/guidance/blob/main/guidance/models/experimental/__init__.py#L0-L5>

API and examples:

* <https://github.com/guidance-ai/guidance/blob/main/docs/api.rst#L0-L50>
* <https://github.com/guidance-ai/guidance/blob/main/README.md#L11-L407>
* <https://github.com/guidance-ai/guidance/blob/main/notebooks/art_of_prompt_design/react.ipynb#L0-L231>
* <https://github.com/guidance-ai/guidance/blob/main/notebooks/art_of_prompt_design/rag.ipynb#L0-L494>

Maintenance signals:

* <https://github.com/guidance-ai/guidance/releases>
* <https://github.com/guidance-ai/guidance/commits/main>

## Remaining Gaps

* I did not execute the package locally in taskos because the user asked for repository and documentation research rather than installation or runtime validation
* Provider-specific real-world behavior, especially for experimental backends, would still need hands-on validation before production adoption

## Unresolved Questions

* Does taskos want a Python-native constrained-generation layer, or a broader orchestration platform spanning multiple runtimes?
* Is notebook visualization relevant to taskos, or would Guidance’s stitch and widget surface area be unnecessary overhead?
* Which providers matter most for taskos in practice, especially if experimental LiteLLM, vLLM, or sglang paths are under consideration?