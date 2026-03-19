# Policy Engine Alternatives Research

## Status: Complete

## Research Topics and Questions

1. **Cedar (Amazon)** — Policy language comparison to OPA/Rego for taskos delegation runtime
2. **Python-native policy evaluation** — Pydantic validators + custom functions as OPA replacement
3. **Oso (osohq.com)** — Polar language authorization, maintenance status, comparison
4. **OPA embedded in Python** — Native Python evaluation without OPA server (opa-python, regorus)

## Context

- Python-first workspace using uv
- First slice has ONE policy check: detect `permissions: write-all` in GitHub Actions workflow
- Policy decisions need structured results (allow, deny, obligations list)
- Policy engine must produce serializable artifacts for evidence pack
- Future slices need richer policy, but first slice is narrow
- Prior research selected OPA for structured allow/deny/obligations decisions (see assurance-runtime-research.md)

---

## Research Findings

### 1. Cedar (cedarpolicy.com)

**Overview:** Cedar is Amazon's open-source policy language (Apache-2.0), designed for authorization decisions. It is purpose-built for RBAC and ABAC patterns. The core engine is written in Rust. Latest release: v4.9.1 (Feb 2026). 1,400 GitHub stars, 62 contributors, actively maintained by Amazon/AWS.

**Language simplicity vs Rego:**

- Cedar is significantly simpler than Rego. Policies are declarative `permit`/`forbid` statements with `when`/`unless` conditions. No custom rule language to learn; closer to natural language.
- Rego has a steeper learning curve: it uses a Datalog-derived logic language that requires learning concepts like unification, comprehensions, partial evaluation, and set semantics.
- Cedar's type system is stronger: schemas define entity types, attributes, and actions. Validation catches type mismatches at authoring time, before evaluation.
- **Winner for simplicity: Cedar.**

**Python SDK availability and maturity:**

- `cedarpy` on PyPI (v4.8.0, Dec 2025). Supports Python 3.9–3.14 on Linux, Mac, Windows. Built with PyO3/maturin (Rust compiled to native Python extension).
- API surface: `is_authorized()`, `is_authorized_batch()`, `validate_policies()`, `format_policies()`.
- **Not officially maintained by AWS/Cedar team** — maintained by k9securityio (third party). Version tracks Cedar engine minor versions.
- Functional for authorization decisions, but community-maintained, not first-party.

**Structured decisions (obligations) — CRITICAL LIMITATION:**

- Cedar returns **only** `Allow` or `Deny` plus the list of determining policy IDs. It does not return structured obligation lists, remediation actions, or arbitrary metadata.
- Cedar's `@annotations` (e.g., `@advice("...")`) are stored on policies but are **not returned in authorization responses**. They have "no impact on policy evaluation."
- The `AuthzResult` from cedarpy provides: `decision` (Allow/Deny), `diagnostics` (determining policies, errors).
- **This is a fundamental mismatch with taskos requirements.** The taskos runtime needs obligation lists (e.g., "replace write-all with contents:read"), not just boolean allow/deny. Implementing obligations would require post-processing: looking up determining policy IDs, then manually mapping them to obligation records — essentially building a separate obligation layer on top of Cedar.
- **OPA/Rego can natively return arbitrary structured JSON** — including violation lists, obligation objects, severity, remediation instructions — because rules can produce any value, not just booleans.

**Entity model vs OPA's arbitrary JSON input:**

- Cedar requires entities (principal, action, resource) with typed schemas. Every authorization query must include a principal entity, an action entity, and a resource entity.
- This is a good fit for "can user X do action Y on resource Z" but is a poor fit for taskos's first policy check: "does this YAML file contain `permissions: write-all`?" There is no natural principal/action/resource decomposition for static file analysis.
- OPA accepts arbitrary JSON input and returns arbitrary JSON output. It is input-model agnostic.

**Performance:** Cedar is designed for fast bounded-latency evaluation — excellent for real-time authorization. This is not a differentiator for taskos since policy evaluation is not on a hot path.

**Verdict: Cedar is not suitable** for the taskos use case. The inability to return structured obligations and the entity model mismatch are disqualifying. Cedar excels at authorization (who can do what) but taskos needs policy analysis (what violations exist and what must be done).

---

### 2. Python-Native Policy Evaluation

**Approach:** Replace OPA entirely with Pydantic models and plain Python policy functions for the first slice.

**What this looks like for slice 1:**

```python
from pydantic import BaseModel
from enum import Enum

class Decision(str, Enum):
    ALLOW = "allow"
    DENY = "deny"

class Obligation(BaseModel):
    action: str
    description: str
    target: str  # JSON path or file reference

class PolicyResult(BaseModel):
    decision: Decision
    violations: list[str]
    obligations: list[Obligation]
    policy_id: str
    policy_version: str

def check_write_all_permissions(workflow_yaml: dict) -> PolicyResult:
    """Check for top-level permissions: write-all in GitHub Actions workflow."""
    permissions = workflow_yaml.get("permissions")
    if permissions == "write-all":
        return PolicyResult(
            decision=Decision.DENY,
            violations=["Top-level permissions: write-all detected"],
            obligations=[Obligation(
                action="replace_permissions",
                description="Replace write-all with least-privilege contents:read",
                target=".permissions",
            )],
            policy_id="github-actions-least-privilege-v1",
            policy_version="1.0.0",
        )
    return PolicyResult(
        decision=Decision.ALLOW,
        violations=[],
        obligations=[],
        policy_id="github-actions-least-privilege-v1",
        policy_version="1.0.0",
    )
```

**What would be gained:**

- Zero new dependencies for slice 1. No Rust compilation, no binary wheel compatibility, no OPA server.
- Full Python-native typing, IDE support, and debuggability.
- Pydantic models are inherently serializable to JSON — evidence pack integration is trivial.
- PolicyResult is a typed contract — test it, version it, serialize it.
- The hardest part of the first slice is the runtime control loop and evidence capture, not the policy logic. This keeps complexity where it matters.

**What would be lost:**

- No formal policy language separation. Policies are code, not declarative documents.
- No static policy analysis (OPA/Cedar can analyze whether policies conflict or are redundant).
- No ecosystem tooling (linting, playground, visualization) that comes with OPA or Cedar.
- Future slices with richer policies (e.g., multi-check pre-execution gates, RBAC on delegation permissions) would need reimplementation or migration.

**Assessment for first slice:** Strongly favorable. One policy check doing YAML key inspection does not justify introducing OPA's Rego language, binary dependency, and operational overhead. The PolicyResult model is a better evidence artifact than OPA's raw JSON because it is typed and validated.

**Risk mitigation:** Define a `PolicyEngine` protocol/interface now. The Python-native implementation is one implementation. OPA or regorus can be plugged in later without changing the runtime's call site.

---

### 3. Oso (osohq.com)

**Status: DEPRECATED. Do not use.**

- The Oso open-source library README carries a prominent "Deprecated" notice (added ~3 years ago).
- Last release: v0.27.1 (Dec 2023). No releases since.
- Last commit activity: ~1–2 years ago. The repository is effectively in maintenance-only mode.
- Oso pivoted to "Oso Cloud" (commercial SaaS authorization service), and the open-source Polar language library is no longer actively developed.
- The deprecation notice states: "We have deprecated the legacy Oso open source library… we'll continue to provide support and critical bug fixes [but not feature development]."

**Verdict: Eliminated.** Oso is not a viable option for new projects. The open-source library is deprecated with no active development, and the company's focus is on their commercial cloud product.

---

### 4. OPA Embedded in Python (regorus)

**Overview of options:**

| Option | Description | Server Required? | Maturity |
|---|---|---|---|
| `opa-python-client` | Python HTTP client for OPA REST API | Yes (OPA server) | Maintained, v2.0.4 (Feb 2026) |
| `regorus` (Microsoft) | Rust Rego interpreter with Python bindings | No (embedded) | Active, v0.9.1 (Feb 2026), 280 stars |
| OPA WASM | Compile Rego to WASM, run via wasmtime | No (embedded) | Possible but complex |

**regorus is the standout option:**

- **Microsoft-maintained** Rust-based Rego evaluator. Actively developed, frequent releases.
- **OPA v1.2.0 compliant** — passes the OPA test suite (minus some builtins like JWT/crypto).
- **Python bindings via PyO3/maturin.** API:
  - `engine = regorus.Engine()`
  - `engine.add_policy("name", rego_source)`
  - `engine.add_data(dict)` / `engine.set_input(dict)`
  - `engine.eval_rule("data.pkg.rule")` → returns native Python value
  - `engine.eval_query("data.pkg")` → returns full OPA-format result
  - Also: `eval_rule_as_json()`, `eval_query_as_json()`, coverage support, custom extensions.
- **10× faster than OPA CLI** (4.6ms vs 45.2ms for ACI policy suite benchmark).
- **No server process required.** Evaluates in-process, embedded in the Python application.
- **Extensible:** supports custom builtins via Python functions (`engine.add_extension()`).
- **Wheel availability:** Bindings must currently be built from source (not published to PyPI). The README says "To avoid operational overhead, we currently don't publish these bindings to various repositories." This is a friction point.

**regorus vs full OPA server:**

- Eliminates the OPA server as an operational dependency.
- Same Rego language, same semantics, same policy files.
- Structured results: Rego rules can produce arbitrary JSON (dicts, lists, objects) — supports obligation lists natively.
- Can return `PolicyResult`-compatible structured output directly from Rego rules.

**Limitation:** Python wheels for regorus are not on PyPI. The project would need to build wheels locally or vendor the build.

---

## Key Discoveries

1. **Cedar is disqualified.** It cannot return structured obligations (only Allow/Deny + policy IDs) and its entity model (principal/action/resource) is a poor fit for static policy analysis of YAML files. Cedar is designed for runtime authorization, not governance policy evaluation.

2. **Oso is deprecated.** Last release Dec 2023, deprecated README, no active development. Not viable.

3. **Python-native policy evaluation is the pragmatic choice for slice 1.** One policy check on a YAML key does not justify an external policy engine. A Pydantic-based PolicyResult model produces better evidence artifacts than raw OPA JSON.

4. **regorus (Microsoft) is the best OPA-in-Python option for future slices.** Embedded evaluation, no server, OPA-compatible Rego, 10× faster, Python bindings. The main friction is that Python wheels are not on PyPI and must be built.

5. **The phased approach is strongly supported by the evidence.** Define a `PolicyEngine` protocol now, implement slice 1 with Python-native policy functions, and plug in regorus when richer Rego policies are needed in slice 2+.

## Clarifying Questions

1. **Is there an expectation that policies must be authored by non-developers?** If policy authors are separate from runtime developers, a declarative language (Rego) has stronger separation-of-concerns benefits. If policies are authored by the same team writing the runtime, Python-native is lower friction.

2. **How many distinct policy checks are planned for slices 2–3?** If the roadmap envisions 5+ diverse policy checks with complex logic within the next 2 slices, earlier adoption of regorus/Rego may be warranted.

## Executive Recommendation

### Recommendation: Phased approach — Python-native for slice 1, regorus for slice 2+

**OPA should NOT remain the selected policy engine for slice 1.** The operational overhead of running or embedding a Rego evaluator for one YAML key-value check is unjustified. The prior research correctly identified OPA's ability to return structured decisions, but the first slice does not exercise that capability at a scale that justifies the dependency.

**Recommended implementation:**

| Slice | Policy Engine | Rationale |
|---|---|---|
| Slice 1 | Python-native (Pydantic models + functions) | One policy check, zero new dependencies, typed serializable evidence artifacts |
| Slice 2+ | regorus (embedded Rego) | Multiple policy checks, declarative policy language, Rego ecosystem tooling, no server needed |

**Key design decision for slice 1:**

Define a `PolicyEngine` protocol interface now:

```python
from typing import Protocol

class PolicyEngine(Protocol):
    def evaluate(self, policy_id: str, input_data: dict) -> PolicyResult: ...
```

Implement `PythonNativePolicyEngine` for slice 1. When slice 2 requires richer policies, implement `RegorusPolicyEngine` behind the same protocol. The runtime control loop never changes.

**Why not Cedar:** Cannot produce structured obligations. Entity model mismatch.
**Why not Oso:** Deprecated, no active development.
**Why not OPA server:** Unnecessary operational complexity. regorus eliminates the server while keeping Rego.
**Why not regorus for slice 1:** Building Python wheels from source and learning Rego for one check is unnecessary overhead. But regorus is the right slice 2 choice.

## References

| Source | URL | Relevance |
|---|---|---|
| Cedar Policy homepage | <https://www.cedarpolicy.com/> | Cedar overview, language features |
| Cedar GitHub (Rust core) | <https://github.com/cedar-policy/cedar> | Active development, v4.9.1 |
| cedarpy on PyPI | <https://pypi.org/project/cedarpy/> | Python bindings, v4.8.0, third-party |
| Cedar docs: terminology | <https://docs.cedarpolicy.com/overview/terminology.html> | Entity model, policy evaluation |
| Cedar docs: policy syntax | <https://docs.cedarpolicy.com/policies/syntax-policy.html> | Annotations, effect, scope, conditions |
| Oso GitHub | <https://github.com/osohq/oso> | Deprecated notice, last release v0.27.1 Dec 2023 |
| regorus GitHub (Microsoft) | <https://github.com/microsoft/regorus> | Rust Rego interpreter, Python bindings, v0.9.1 |
| regorus Python bindings | <https://github.com/microsoft/regorus/tree/main/bindings/python> | API, usage examples |
| OPA GitHub | <https://github.com/open-policy-agent/opa> | OPA core, v1.14.1 |
| opa-python-client on PyPI | <https://pypi.org/project/opa-python-client/> | HTTP client for OPA server, v2.0.4 |
| taskos assurance-runtime research | assurance-runtime-research.md | Prior OPA selection context |
