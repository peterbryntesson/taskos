---
title: Demo Scenario Research
description: Research selecting the first demo scenario for the AI Delegation Framework and defining its validator failure, recourse flow, and evidence artifacts
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: overview
keywords:
  - ai delegation
  - demo scenario
  - validation failure
  - recourse
  - evidence pack
estimated_reading_time: 9
---

## Research Scope

Primary document: [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)

Related local inputs:

* [shared-architecture-research.md](./shared-architecture-research.md)
* [assurance-runtime-research.md](./assurance-runtime-research.md)
* [task-contract-studio-research.md](./task-contract-studio-research.md)
* [delegation-theory-research.md](./delegation-theory-research.md)

Research questions:

1. What concrete delegated engineering task is the best first demo for proving contract authoring, bounded execution, validation failure, recourse, and evidence packaging?
2. What exact validator failure should be intentionally triggered so the demo is repeatable and legible?
3. What artifacts should be shown before and after recourse?
4. Which scenario should be selected over alternatives such as CI workflow editing, documentation changes, or schema-generation tasks, and why?

## Research Status

Status: Complete

## Research Log

* Loaded the fallback researcher-subagent instructions from the hve-core extension path requested in the task
* Loaded markdown and writing-style instructions because this task creates a markdown research artifact
* Read the main AI Delegation Framework research brief and the related architecture, runtime, contract, and delegation theory notes
* Pulled external evidence from JSON Schema reference material and GitHub Actions workflow syntax documentation to compare deterministic validator design against workflow-complexity tradeoffs

## Executive Recommendation

The best first demo is a narrow workflow-hardening delegation, not a broad workflow repair, not a documentation task, and not a pure schema-generation task.

Recommended exact scenario:

* Start from one synthetic GitHub Actions workflow fixture, for example `.github/workflows/demo-ci.yml`, that is intentionally over-permissive and otherwise simple
* Feed a plain-English task into Task Contract Studio: harden the pull-request workflow so it uses explicit least-privilege token permissions and a concurrency guard, while editing only that one workflow file
* Publish a canonical contract that limits writes to `.github/workflows/demo-ci.yml`, disallows network and deployment actions, and requires a structured patch summary plus evidence references
* Run the Runtime against a seeded first candidate that still contains `permissions: write-all`
* Fail a policy validator on that exact line
* Trigger one repair-style recourse path that rewrites the workflow to an explicit least-privilege permission map and then revalidates
* Emit a final evidence pack that contains the contract, both candidate artifacts, both validation results, the recourse record, and the manifest tying them together

This is the strongest first demo because it proves all five required framework claims in one small story:

* Contract authoring is visible because the plain-English request becomes an explicit scope, permission, validation, and evidence contract
* Bounded execution is visible because the runtime is allowed to touch only one file and one class of artifact
* Validation failure is visible because the first candidate violates one simple policy rule in a human-readable way
* Recourse is visible because the runtime repairs the candidate and links the second attempt to the first
* Evidence packaging is visible because the before and after artifacts are concrete file-level outputs, not abstract scores alone

## Key Findings

### 1. The winning scenario should be a bounded configuration-hardening task

The architecture and runtime research both favor a first demo that is inspectable, deterministic, and narrow. A single workflow-hardening task fits that better than a broad engineering repair because it gives the contract a crisp write boundary and gives the runtime a static validation target.

This aligns with the earlier local findings:

* The first slice should be one narrow vertical path with one predictable failure and one recourse path: [shared-architecture-research.md](./shared-architecture-research.md)
* The runtime demo should show an explicit control loop, not opaque success: [assurance-runtime-research.md](./assurance-runtime-research.md)
* The contract should encode scope, permissions, validation, recourse, and evidence, not act as a prompt wrapper: [task-contract-studio-research.md](./task-contract-studio-research.md)
* The first delegated task should emphasize verifiability and low subjectivity: [delegation-theory-research.md](./delegation-theory-research.md)

The task also fits the current repository state. The workspace is effectively greenfield and contains only research artifacts, so the first demo should not depend on an existing application, existing tests, or a live deployment target. A single seeded workflow fixture avoids those dependencies while still feeling like real engineering work.

### 2. The first failure should be seeded by the demo harness, not left to model randomness

The most important practical discovery is that the validation failure must be intentional in the harness, not accidental in the model. If the demo depends on hoping the executor makes a mistake, the failure path becomes fragile and non-repeatable.

The harness should therefore seed the first candidate artifact in a known-invalid state and let the runtime catch it. That keeps the governance story honest because the runtime is still doing real validation and recourse work, but it removes randomness from the demo narrative.

### 3. The best intentional failure is a single least-privilege policy violation

The exact validator failure should be:

* Validator ID: `policy.github_actions.explicit_permissions`
* Trigger condition: the first candidate workflow contains top-level `permissions: write-all`
* Expected repair: replace `write-all` with an explicit least-privilege map, such as `contents: read`, plus any narrowly justified additional keys if the scenario needs them

This is stronger than using a syntax error or a failing unit test for the first demo.

Why it works:

* It is deterministic. Static analysis of one YAML field does not depend on runner images, network conditions, or external services.
* It is legible. The audience can see the bad line and the good line without needing deep domain context.
* It is governance-shaped. The failure is about a policy boundary, which is exactly what the framework is supposed to prove.
* It stays bounded. The runtime can repair the workflow without expanding scope or touching unrelated files.

The external GitHub documentation supports this choice. GitHub Actions explicitly supports top-level `permissions`, and when permissions are specified, unspecified scopes are set to `none`. GitHub also documents the existence of `write-all`, which makes it a realistic but visibly over-broad starting point: <https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions>.

By contrast, GitHub Actions workflow syntax has many orthogonal moving parts, including event filters, path filters, permissions, concurrency, runners, job dependencies, and reusable workflows. That complexity makes a broad "fix the CI workflow" task harder to explain cleanly in a first demo: <https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax>.

### 4. The best recourse is repair and revalidate, not retry and not human escalation

The runtime research already concluded that the strongest demo recourse set is repair, retry, and escalate, with repair as the cleanest first case for deterministic output failures. This scenario should use only the repair path in the first demo because it is the most legible.

Recommended recourse event:

* Recourse type: `repair_and_revalidate`
* Parent attempt: `attempt_001`
* Child attempt: `attempt_002`
* Repair input: validator findings plus the original contract scope and permission rules
* Stop condition: validator passes or the same validator fails again, in which case the runtime can surface a stretch-goal escalation gate later

This matches the runtime recommendation that demo recourse should be explicit, typed, and evidence-bearing: [assurance-runtime-research.md](./assurance-runtime-research.md)

### 5. The evidence pack should show the audience the whole governance loop, not only the final answer

The artifact set should be staged as two visible bundles: before recourse and after recourse.

Before recourse, show these artifacts:

* Plain-English task brief
* Canonical task contract
* Backend renderer output or instruction pack for the selected executor
* Runtime request envelope for `attempt_001`
* Seeded invalid workflow candidate containing `permissions: write-all`
* Validation report for `attempt_001` with the single failing policy finding
* Trace or step journal excerpt showing the failure checkpoint
* Recourse decision record that links `attempt_001` to the repair path

After recourse, show these artifacts:

* Repaired workflow candidate or unified diff for `attempt_002`
* Validation report for `attempt_002` showing pass
* Validator delta summary showing exactly what changed between attempts
* Updated trace or step journal excerpt showing repair and revalidation
* Final evidence manifest that references contract, both candidates, both validation reports, the recourse record, and the final outcome

If the team wants the most legible live-demo sequence, the on-screen progression should be:

1. Task brief
2. Contract preview
3. First candidate workflow with the bad permission line highlighted
4. Policy validator failure
5. Recourse record
6. Second candidate workflow or diff with the repaired permission map highlighted
7. Passing validator result
8. Final evidence manifest

## Exact Scenario Definition

Use this delegated task statement for the first demo:

> Harden the repository's pull-request CI workflow fixture so it uses explicit least-privilege GitHub token permissions and a concurrency guard. You may edit only `.github/workflows/demo-ci.yml`. Do not modify application code, deployment files, or documentation. Produce the updated workflow, a structured patch summary, validation results, and an evidence manifest.

Recommended contract characteristics:

* Criticality: medium
* Uncertainty: low
* Verifiability: high
* Reversibility: high
* Contextuality: medium
* Subjectivity: low

Recommended write scope:

* `.github/workflows/demo-ci.yml`

Recommended validators:

* YAML parse validator
* Workflow policy validator for explicit least-privilege permissions
* Optional policy validator for required top-level concurrency

Recommended initial failure setup:

* Seed `attempt_001` so the candidate workflow still uses `permissions: write-all`
* Keep all other fields valid enough that the audience sees one clear failure, not a pile of unrelated ones

## Alternative Analysis

| Scenario | Strengths | Weaknesses | Decision |
| --- | --- | --- | --- |
| Narrow workflow hardening of one seeded GitHub Actions file | Real repository mutation, strong bounded-execution story, deterministic policy validation, clear before-and-after evidence | Still uses workflow domain concepts, so the fixture should stay intentionally small | Select |
| Broad CI workflow repair | Familiar engineering task and already hinted at in the primary brief | Too many moving parts for a first demo, including triggers, runners, actions, shell behavior, and possible test or environment variance | Reject for first demo |
| Documentation change | Easy to stage and easy to reverse | Weak validation semantics, higher subjectivity, and less persuasive recourse story | Reject |
| Pure schema-generation task | Extremely deterministic and greenfield-friendly | Too meta for the first story, weaker bounded-file-execution narrative, and less visibly tied to real repository operations | Reject as the first demo, keep as a strong second demo |

The schema-generation option is the closest alternative. JSON Schema gives excellent deterministic validation, especially around `required`, `additionalProperties: false`, and conditional requirements such as `dependentRequired`: <https://json-schema.org/understanding-json-schema/reference/object> and <https://json-schema.org/understanding-json-schema/reference/conditionals>.

That makes schema authoring a strong second demo. It loses the first-slot decision because it risks collapsing the story into authoring-only behavior. The workflow-hardening scenario better demonstrates that the framework governs an engineering action against a repository artifact, not only schema synthesis.

## Decisive Answers To The Research Questions

1. Best concrete delegated engineering task:
  Harden one synthetic pull-request GitHub Actions workflow fixture by replacing over-broad token permissions with an explicit least-privilege map and adding a concurrency guard, with writes restricted to one workflow file.
2. Exact intentional validator failure:
  Fail `policy.github_actions.explicit_permissions` on a seeded first candidate that contains top-level `permissions: write-all`.
3. Artifacts to show before and after recourse:
  Before recourse, show task brief, canonical contract, renderer output, runtime envelope, invalid candidate, validation failure report, trace excerpt, and recourse decision record. After recourse, show repaired candidate or diff, passing validation report, validator delta, updated trace excerpt, and final evidence manifest.
4. Scenario selection over alternatives:
  Select the narrow workflow-hardening task because it is the best balance of real repository mutation, bounded execution, deterministic failure, visible recourse, and legible evidence. Reject documentation changes as too subjective, reject broad CI repair as too noisy for a first demo, and reject pure schema generation as too meta for the first story even though it remains a strong follow-on scenario.

## References And Evidence

Local evidence:

* [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)
* [shared-architecture-research.md](./shared-architecture-research.md)
* [assurance-runtime-research.md](./assurance-runtime-research.md)
* [task-contract-studio-research.md](./task-contract-studio-research.md)
* [delegation-theory-research.md](./delegation-theory-research.md)

External evidence:

* GitHub Actions workflow syntax reference: <https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax>
* GitHub Actions `permissions` reference: <https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions>
* JSON Schema object reference: <https://json-schema.org/understanding-json-schema/reference/object>
* JSON Schema conditional reference: <https://json-schema.org/understanding-json-schema/reference/conditionals>

## Recommended Next Research

* Define the exact contract JSON for the selected workflow-hardening scenario
* Define the minimal workflow fixture content so the only intentional failure is `permissions: write-all`
* Decide whether the first demo should include the optional concurrency validator or keep concurrency as a visible but non-failing requirement
* Decide whether the evidence manifest in the first demo should include digests only or digests plus signatures
* Draft the exact live-demo script and screen order so the failure and recourse steps remain under five minutes

## Clarifying Questions

* Should the first demo include a human approval checkpoint after recourse failure, or should approval remain a second-slice capability?
* Does the team want the first demo to use a real executor backend, such as Copilot CLI, or a stubbed executor with recorded candidate outputs for maximum determinism?