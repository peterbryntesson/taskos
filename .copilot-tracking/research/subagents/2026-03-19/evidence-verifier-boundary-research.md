---
title: Evidence and Verifier Boundary Research for the AI Delegation Framework First Slice
description: Research analysis on evidence-pack signing posture and verifier scope for the first-slice TaskOS governed delegation demo.
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: reference
keywords:
  - ai delegation framework
  - evidence pack
  - verifier
  - provenance
  - signatures
estimated_reading_time: 10
---

## Research scope

This subagent research document evaluates the first-slice boundary for TaskOS evidence packaging and verifier behavior.

## Research questions

1. What evidence-package patterns are practical for a hackathon-grade governed delegation demo?
2. Should the first-slice evidence pack use digests only or digests plus signatures?
3. Should the first-slice Verifier validate structure only or selectively replay validators and checks?
4. What boundary best preserves future extensibility toward stronger provenance, attestations, and signatures?
5. What exactly should the Verifier do and not do in the first slice?

## Local sources to review

* .copilot-tracking/research/2026-03-19/ai-delegation-framework-research.md
* .copilot-tracking/research/subagents/2026-03-19/assurance-runtime-research.md
* .copilot-tracking/research/subagents/2026-03-19/approval-gate-research.md
* .copilot-tracking/research/subagents/2026-03-19/delegation-theory-research.md

## External sources to review

* Provenance and attestation patterns from W3C PROV, in-toto, SLSA, DSSE, and Sigstore guidance
* Verifier and replay patterns from workflow, provenance, and supply-chain verification systems where relevant

## Inputs used

Local research inputs:

* .copilot-tracking/research/2026-03-19/ai-delegation-framework-research.md
* .copilot-tracking/research/subagents/2026-03-19/assurance-runtime-research.md
* .copilot-tracking/research/subagents/2026-03-19/approval-gate-research.md
* .copilot-tracking/research/subagents/2026-03-19/delegation-theory-research.md

External references:

* in-toto overview: <https://in-toto.io/>
* SLSA provenance specification: <https://slsa.dev/spec/v1.1/provenance>
* SLSA artifact verification guidance: <https://slsa.dev/spec/v1.1/verifying-artifacts>
* DSSE envelope specification: <https://github.com/secure-systems-lab/dsse/blob/master/envelope.md>
* Sigstore Cosign verification guidance: <https://docs.sigstore.dev/cosign/verifying/verify/>
* in-toto attestation specification overview: <https://github.com/in-toto/attestation/blob/main/spec/v1/README.md>
* in-toto bundle specification: <https://github.com/in-toto/attestation/blob/main/spec/v1/bundle.md>
* in-toto statement specification: <https://github.com/in-toto/attestation/blob/main/spec/v1/statement.md>

## Research status

Status: Complete

## Executive recommendation

The first slice should use a digest-indexed evidence manifest without required signatures, and the Verifier should do more than structure-only validation but less than full replay.

Specifically:

* The evidence pack should be a small directory or zip bundle with one manifest, digested artifacts, and explicit references to contract, policy results, approvals, trace bundle, validator reports, outputs, and recourse records.
* The manifest should reserve extension points for future DSSE or in-toto attestations, but signature verification should not be a required claim in slice one.
* The Verifier should validate schema, required artifacts, digests, referential integrity, and a narrow set of deterministic replayable checks such as JSON Schema validation and, if packaged inputs are complete, OPA policy replay.
* The Verifier should not re-run the agent, re-execute tools, or claim to prove that the original runtime execution actually happened exactly as recorded.

This boundary preserves future extensibility toward signed provenance while keeping the first slice credible, explainable, and implementable in a hackathon timeline.

## Research log

* Loaded repository and fallback researcher-subagent instructions from the hve-core location because the workspace does not contain `.github/agents/**/researcher-subagent.agent.md`.
* Reviewed the current main framework research and runtime, approval, and delegation-theory subagent notes.
* Confirmed the repository is still research-only, so the recommendation should optimize for a narrow, greenfield first slice.
* Reviewed provenance and attestation patterns from SLSA, in-toto, DSSE, and Sigstore to compare digest-only manifests against signed envelopes and to understand what production verifiers actually check.

## Findings

### 1. A hackathon-grade evidence pack should be a manifest-centered bundle, not a raw log dump

The local architecture research already points to a PROV-inspired manifest that references evidence artifacts by digest rather than embedding everything into one opaque log file. That is still the right center of gravity for the first slice.

Practical patterns for the first-slice demo:

1. Digest-indexed manifest bundle
2. Signed manifest or DSSE-wrapped manifest
3. Multi-attestation bundle such as in-toto JSON Lines with one or more signed statements

For this repository, the first pattern is the strongest starting point.

Why:

* It matches the existing local research direction toward a PROV-inspired evidence manifest and independent verifier.
* It gives reviewers a concrete package they can inspect offline without needing supply-chain infrastructure.
* It keeps the implementation centered on a clear artifact model: subjects, artifact references, digests, schemas, approvals, validations, and recourse history.

The second and third patterns are valuable future states, but they move the first slice from governed delegation into signer identity, key management, and trust-distribution work.

### 2. Digest-only is the better first-slice posture than mandatory signatures

The main trust distinction is simple.

* Digest-only manifests prove internal consistency inside the evidence pack once you trust the manifest itself.
* Signed manifests add producer authentication and out-of-band tamper evidence, but only if the verifier also trusts the signer identity, certificate chain, or public key distribution path.

External guidance reinforces that signatures are only part of verification, not the whole story:

* SLSA verification starts from a configured root of trust, verifies the attestation envelope signature, then checks that the subject digest matches the artifact and that the provenance meets expected values.
* Sigstore verification similarly depends on a trusted key, certificate identity, issuer, or bundled trust material. It can support offline verification with local keys or bundles, but that still requires a trust root and bundle-handling logic.
* DSSE provides a standard signed envelope format, but it is specifically a signature and serialization layer. It does not define the policy expectations or trust roots that make a signature meaningful.

That means signed manifests are only genuinely stronger if slice one also defines at least one of these:

* a stable public key distribution story
* a trusted certificate or issuer policy
* a signed bundle format and verification UX
* a signer identity claim the audience can actually understand and trust

For a hackathon demo, that is usually the wrong place to spend complexity budget.

### 3. Signed manifests help credibility only when the audience believes the signer story

Signatures sound impressive, but in a demo they can easily become ceremony without trust.

If the team ships a self-signed manifest with an ad hoc key that the verifier accepts because it is hard-coded into the demo, the result is only marginally more credible than a digest-only pack. It proves the team can perform local signing, but it does not strongly prove producer identity or organizational trust.

By contrast, a clean digest manifest with explicit references, stable schemas, approval records, validator results, and replayable deterministic checks gives a more honest and legible assurance story:

* here is the contract
* here is what was claimed to happen
* here are the exact artifacts
* here are the digests
* here are the validators and approvals
* here is what an independent verifier can check offline right now

That is more aligned with the first-slice goal of governed delegation rather than maximal cryptographic provenance.

### 4. Structure-only verification is too weak for the first slice

Pure structural verification would mean the Verifier only checks that:

* the manifest parses
* required fields are present
* referenced files exist
* schemas line up

That is necessary but not sufficient.

If the Verifier stops there, it cannot catch:

* mismatched digests
* validator reports that do not actually correspond to the packaged outputs
* policy decisions that do not match the packaged policy input snapshot
* final outputs that fail the referenced JSON Schema even though a report claims pass

The first slice needs at least a narrow independent recomputation story or the Verifier becomes a fancy linter for metadata.

### 5. Full replay is also the wrong first-slice boundary

Full replay would ask the Verifier to re-run the same execution path the runtime took, including agent behavior, tool calls, or external interactions.

That is not appropriate for slice one because:

* agentic execution is often nondeterministic
* external tools, clocks, and environments may have changed
* replaying side-effecting actions is dangerous or impossible
* the verifier boundary becomes another runtime rather than an independent checker

This distinction is consistent with external provenance systems. SLSA verification is about verifying provenance, signatures, subjects, and expected parameters, with optional recursive dependency checks. It is not about redoing the original build or execution as part of normal verification.

### 6. The right middle ground is selective replay of deterministic checks only

The best first-slice verifier boundary is:

* always validate structure and digests
* selectively replay deterministic validators and checks when the evidence pack contains exact inputs, versions, and local rules needed to do so safely
* never replay nondeterministic or side-effecting execution steps

Good slice-one replay candidates:

* JSON Schema validation of the final output against the schema pinned in the pack
* OPA policy replay against a packaged input snapshot and pinned policy bundle version or digest
* deterministic path-scope checks, such as ensuring outputs only modify allowed files
* approval-target digest matching, such as verifying that the approved digest is the same artifact digest that was later accepted

Bad slice-one replay candidates:

* rerunning the LLM call
* rerunning the whole runtime controller
* rerunning tools that depend on live services or mutable repository state
* recreating traces from scratch and comparing them to the original trace

### 7. Future extensibility should be designed into the manifest now

The first-slice manifest should intentionally resemble the artifact descriptor patterns used by in-toto and SLSA without fully adopting their envelope stack yet.

Useful future-compatible choices:

* identify artifacts by `name`, `media_type`, and `digest`
* keep a clear `subject` or `outputs` section for the main artifact(s) under review
* version the manifest schema and treat unknown fields as ignorable extensions where safe
* reserve an `attestations` or `signatures` section for later DSSE or in-toto statements
* keep the verifier policy monotonic where possible, so ignoring future extensions does not turn a failure into a pass

That makes it straightforward to evolve from:

* slice one: custom digest manifest
* slice two: DSSE-signed manifest
* slice three: per-step signed attestations or `.intoto.jsonl` bundles

without replacing the core evidence model.

## Trade-off analysis

### Digest-only manifest versus signed manifest

| Option | Trust properties | Implementation cost | Offline verification | Demo credibility | Assessment |
| --- | --- | --- | --- | --- | --- |
| Digest-only manifest | Proves internal integrity only if the manifest itself is trusted | Low | Excellent | Strong if framed honestly around inspectability and deterministic checks | Best first-slice choice |
| Manifest plus ad hoc local signature | Adds origin authentication only within the demo's own trust setup | Medium | Good | Mixed, because the trust root is usually demo-specific and weakly meaningful | Not worth the added complexity in slice one |
| Manifest or attestations with real signer identity and trust root | Strongest authenticity story | High | Good to strong, depending on bundles and local roots | Strong, but requires key distribution, signer policy, and better verifier UX | Best later-slice goal |

### Structure-only versus selective replay

| Option | What it proves | Complexity | Main weakness | Assessment |
| --- | --- | --- | --- | --- |
| Structure only | Package is well-formed and internally referenced | Low | Too weak to independently validate claimed pass states | Not enough |
| Selective replay of deterministic checks | Package is well-formed, internally consistent, and key deterministic claims still hold | Medium | Does not prove original execution happened exactly as recorded | Best first-slice choice |
| Full replay of runtime behavior | Attempts to reconstruct end-to-end execution | High | Nondeterminism, side effects, and verifier scope explosion | Wrong first-slice boundary |

## Recommended first-slice boundary

### Evidence posture

Use a digest-indexed manifest with unsigned artifacts for slice one.

Required properties:

* all referenced artifacts are present in the pack
* each artifact is identified by stable path or logical name plus digest
* the final output, validator reports, approval records, and policy decisions are all explicit artifacts or inline records with stable digests
* the manifest schema includes optional extension points for later signatures or attestations

Not required in slice one:

* DSSE envelope verification
* Sigstore keyless verification
* transparency-log verification
* a public-key or certificate distribution story

### Verifier scope recommendation

The Verifier should be an independent offline checker for integrity and deterministic claims, not a second runtime.

It should validate:

1. Manifest schema and version.
2. Presence of required artifacts.
3. Recomputed digests for all referenced artifacts.
4. Referential integrity across attempts, approvals, recourse links, and output references.
5. Output schema conformance for packaged outputs.
6. Deterministic replayable checks when exact inputs are available, especially:
   * JSON Schema output validation
   * OPA policy replay against the packaged input snapshot
   * approval-target digest matching
   * allowed-scope or side-effect boundary checks if encoded deterministically

It should not:

1. Re-run the agent or LLM.
2. Re-execute external tools or mutate the workspace.
3. Reproduce the runtime trace by replaying the whole workflow.
4. Claim non-repudiation or producer identity authenticity.
5. Depend on network calls, transparency logs, or external services to produce a pass result.
6. Convert missing evidence into inferred success.

The verifier output should distinguish clearly between:

* `integrity_passed`
* `schema_passed`
* `deterministic_checks_passed`
* `authenticity_not_evaluated`

That last status is important because it avoids overstating what digest-only evidence can prove.

## Concrete evidence manifest example

```json
{
  "manifest_version": "1.0",
  "pack_type": "taskos.evidence-pack",
  "task_id": "task_fix_ci_workflow_001",
  "attempt_id": "attempt_002",
  "status": "accepted",
  "subject": {
    "name": "final_patch",
    "media_type": "application/json",
    "digest": {
      "sha256": "3f6a6d4c5d4c2967d7134f7a8b30b53f6d7c5ab5c1d1e9b6f0ed0f2196f42abc"
    },
    "path": "artifacts/final-output.json"
  },
  "contract": {
    "path": "artifacts/contract.json",
    "schema": "schemas/task-contract.schema.json",
    "digest": {
      "sha256": "1b1f92d32372fb71cd4aa5f0a1c3f0b6fc5c6f834f4a3dbf2a59b63ff1f2a111"
    }
  },
  "policy_checks": [
    {
      "stage": "pre_execution",
      "engine": "opa",
      "input_path": "artifacts/policy-input-pre.json",
      "result_path": "artifacts/policy-result-pre.json",
      "policy_bundle_digest": {
        "sha256": "440d9cb1466f2f502dc7ea6976de5e123a4037c2d8dbeb8899448b9f3563f222"
      },
      "result_digest": {
        "sha256": "526f44f40381965a30b0fce8ce38007d61c570ab2f2f4c7b0f7a2044af1ce333"
      }
    }
  ],
  "validations": [
    {
      "validator": "json_schema",
      "schema": "schemas/final-output.schema.json",
      "report_path": "artifacts/validation-schema.json",
      "report_digest": {
        "sha256": "a538a19e6db8d6a93dbed88d0a64fe9d5a8f0b29225f0f6040f3c5d1346dc444"
      },
      "replayable": true
    },
    {
      "validator": "policy",
      "report_path": "artifacts/validation-policy.json",
      "report_digest": {
        "sha256": "5f4364f74944e5d54a5d1731b865d5eeaf6ec9df43b676801b7551c4c4c7d555"
      },
      "replayable": true
    }
  ],
  "approvals": [
    {
      "gate_id": "pre_side_effect_001",
      "approved_subject_digest": {
        "sha256": "9c0e6fd0a80b7d8690d7d392d4ff0d2d9e478ac5b9583814a0138e52c727d666"
      },
      "decision": "approve",
      "approver": "demo.operator",
      "timestamp": "2026-03-19T16:22:15Z",
      "record_path": "artifacts/approval-001.json"
    }
  ],
  "recourse": [
    {
      "type": "repair_and_revalidate",
      "source_attempt": "attempt_001",
      "result_attempt": "attempt_002",
      "record_path": "artifacts/recourse-001.json"
    }
  ],
  "trace": {
    "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
    "path": "artifacts/trace.json",
    "digest": {
      "sha256": "e0b9380cc7c02bd5a7cb0a6cb3dded917af95fa6a91de2943550f2c94f20a777"
    }
  },
  "artifacts": [
    {
      "name": "final-output",
      "path": "artifacts/final-output.json",
      "media_type": "application/json",
      "digest": {
        "sha256": "3f6a6d4c5d4c2967d7134f7a8b30b53f6d7c5ab5c1d1e9b6f0ed0f2196f42abc"
      }
    },
    {
      "name": "trace",
      "path": "artifacts/trace.json",
      "media_type": "application/json",
      "digest": {
        "sha256": "e0b9380cc7c02bd5a7cb0a6cb3dded917af95fa6a91de2943550f2c94f20a777"
      }
    }
  ],
  "attestations": [],
  "signatures": []
}
```

The important design choice here is that `attestations` and `signatures` already exist as optional extension points, but an empty list is valid in slice one.

## Verifier responsibilities

### What the Verifier should do

* Open the evidence pack from disk with no network dependency.
* Validate the manifest against the evidence-manifest schema.
* Fail closed on missing required artifacts, broken references, or digest mismatches.
* Recompute digests for every referenced artifact.
* Validate the subject or final output against the declared output schema.
* Re-run a narrow allowlist of deterministic validations when the pack includes exact inputs.
* Check that approvals, recourse links, and final status are internally consistent.
* Emit a machine-readable verification report plus a short human-readable summary.

### What the Verifier should not do

* It should not act as a policy authoring tool.
* It should not infer missing runtime evidence.
* It should not re-run the original delegation process.
* It should not attempt to prove the human approver's real-world identity.
* It should not claim cryptographic provenance authenticity when the pack is unsigned.
* It should not require cloud access or transparency-log access to produce a useful result.

## References and evidence

Local evidence:

* The main framework research already selected a digest-indexed, PROV-inspired evidence manifest and called out the open decision on digests-only versus signatures and verifier depth: [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md)
* The runtime research recommends a PROV-inspired manifest, explicit validation artifacts, and an independent verifier focused on evidence-pack validation rather than opaque runtime trust: [assurance-runtime-research.md](./assurance-runtime-research.md#L311)
* The approval-gate research establishes that approval records belong in the evidence manifest and should capture approved digests directly: [approval-gate-research.md](./approval-gate-research.md#L173)
* The delegation-theory research argues for transitive accountability and future attestation chains, but treats stronger cryptographic mechanisms as a later-slice enhancement rather than a first-slice requirement: [delegation-theory-research.md](./delegation-theory-research.md#L95)

External evidence:

* SLSA provenance models artifacts around subjects, parameters, dependencies, and builder/run details so consumers can verify artifacts against expectations rather than re-executing the original process: <https://slsa.dev/spec/v1.1/provenance>
* SLSA artifact verification requires roots of trust, signature verification, subject-digest matching, and expectation checking. It explicitly frames verification as signature plus expectation checking, with recursive dependency checks optional: <https://slsa.dev/spec/v1.1/verifying-artifacts>
* DSSE provides a standard envelope for signed payloads and warns that implementations must verify the exact payload bytes passed upward, which is a useful future direction but extra work for slice one: <https://github.com/secure-systems-lab/dsse/blob/master/envelope.md>
* Sigstore Cosign supports local key verification and bundle-based verification, including offline-oriented bundle flows, but it still presumes a meaningful key, issuer, or trust-root story: <https://docs.sigstore.dev/cosign/verifying/verify/>
* in-toto statements bind attestations to subjects by digest, which aligns well with the manifest's `subject` and artifact-digest design: <https://github.com/in-toto/attestation/blob/main/spec/v1/statement.md>
* in-toto bundles group multiple attestations but are not authenticated as a whole, which supports treating multi-attestation bundles as a later evolution rather than a first-slice prerequisite: <https://github.com/in-toto/attestation/blob/main/spec/v1/bundle.md>

## Next research

* Define the exact deterministic-check allowlist for the first verifier CLI
* Decide whether OPA replay in slice one requires bundling policy source or only a policy bundle digest plus frozen evaluation output
* Choose whether slice two should sign the entire manifest, selected validator outputs, or per-step attestations first
* Define the zip or folder-on-disk packaging convention for evidence export and verifier input

## Clarifying questions

None required for this research pass.

## References and evidence

To be completed during research.

## Next research

* Compare digest-only manifest patterns against signed envelope patterns for offline verification and implementation cost
* Determine whether replayable verification is necessary for first-slice credibility or whether deterministic consistency checks are sufficient
* Produce a concrete manifest example and explicit verifier responsibility list

## Clarifying questions

None at this stage.