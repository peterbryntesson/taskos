<!-- markdownlint-disable-file -->
---
title: Checkpoint Persistence Format and Testing Strategy Research
description: Research resolving the checkpoint persistence format (JSON vs SQLite) and defining the testing strategy for the first-slice taskos AI delegation framework
author: GitHub Copilot
ms.date: 2026-03-19
ms.topic: reference
keywords:
  - taskos
  - checkpoint persistence
  - sqlite
  - json
  - testing strategy
  - pytest
  - evidence pack
  - verifier
estimated_reading_time: 15
---

## Research scope

This subagent research document resolves two gaps left by the main AI delegation framework research:

1. **Checkpoint persistence format**: JSON files versus SQLite for the runtime checkpoint store
2. **Testing strategy**: Unit, integration, snapshot, and verifier testing approach for the first slice

## Research questions

### Part 1: Checkpoint persistence format

1. JSON files vs SQLite for checkpoint persistence in a Python-first `uv` workspace
2. Whether a hybrid approach (JSON files plus SQLite index) is worth the complexity
3. Practical first-slice checkpoint layout including directory structure, naming, and atomicity

### Part 2: Testing strategy

1. What testing approach the first slice should adopt (unit, integration, snapshot)
2. How the demo fixture should be tested (mock LLM vs seeded response)
3. How the independent verifier should be tested

## Research status

Status: **Complete**

## Inputs used

### Local research inputs

- [ai-delegation-framework-research.md](../../2026-03-19/ai-delegation-framework-research.md): Main research noting "JSON files or SQLite — to be confirmed" and no testing strategy
- [runtime-controller-choice-research.md](./runtime-controller-choice-research.md): Custom phase machine decision with `save_checkpoint`, `load_latest`, `append_event`, `list_history` persistence interface
- [implementation-stack-research.md](./implementation-stack-research.md): Python-first `uv` workspace with `packages/assurance_runtime/`, `packages/independent_verifier/`, `packages/shared_testkit/`
- [evidence-verifier-boundary-research.md](./evidence-verifier-boundary-research.md): Digest-indexed manifest, verifier checks schema + digests + referential integrity + deterministic replay allowlist
- [demo-scenario-research.md](./demo-scenario-research.md): Seeded `permissions: write-all` → `contents: read` repair flow
- [demo-contract-fixture-research.md](./demo-contract-fixture-research.md): Fixture layout with `seed/` and `expected/` directories, validator hooks, approval checkpoint
- [approval-gate-research.md](./approval-gate-research.md): Single `approval.pre_apply_patch` gate before first side effect

### External references

- Python sqlite3 module: <https://docs.python.org/3/library/sqlite3.html>
- SQLite WAL mode: <https://www.sqlite.org/wal.html>
- pytest fixtures: <https://docs.pytest.org/en/stable/how-to/fixtures.html>
- uv workspaces: <https://docs.astral.sh/uv/concepts/projects/workspaces/>

## Research log

- Loaded all existing subagent research to understand the exact runtime controller shape, evidence pack layout, and demo scenario
- Confirmed the runtime controller defines ~8 phases: `created`, `policy_checked`, `awaiting_approval`, `executing`, `validating`, `recourse_pending`, `repairing`, `completed`, `failed`
- Confirmed the persistence interface needs: `save_checkpoint`, `load_latest`, `append_event`, `list_history`
- Confirmed the evidence pack is a directory or zip bundle referencing contract, traces, validator outputs, approvals, recourse records, and a final manifest
- Confirmed the recommended repo layout includes a `packages/shared_testkit/` package for shared test fixtures
- Researched Python sqlite3 WAL mode capabilities and atomic write patterns
- Researched pytest fixture system for workspace-level testing patterns
- Analyzed checkpoint volume for a single demo run (~10-15 checkpoint writes total)

---

## Part 1: Checkpoint persistence format

### Analysis: What the runtime actually persists

Based on the runtime controller research, each run produces:

| Artifact | Count per run | Size estimate |
| --- | --- | --- |
| Initial checkpoint (`created`) | 1 | ~1-2 KB JSON |
| Phase transition checkpoints | 6-8 | ~1-2 KB each |
| Event records (policy, approval, validation, recourse) | 4-6 | ~0.5-2 KB each |
| Final checkpoint (`completed` or `failed`) | 1 | ~2-3 KB |

**Total per run**: ~12-16 records, ~15-30 KB of structured data.

This is a tiny volume. The first slice runs one demo scenario at a time. There is no concurrent multi-run scheduling, no distributed workers, and no need for cross-run querying.

### Option A: JSON files

Definition: Each checkpoint and event is written as a separate JSON file under a run-specific directory.

**Strengths**:

- Human-readable without any tools — `cat` or `jq` is enough to inspect any checkpoint
- Git-friendly — diffs show exactly what changed between phases
- Evidence pack assembly is trivial — copy checkpoint files directly into the evidence bundle
- Verifier can read checkpoints without any database driver
- Zero additional dependencies beyond Python stdlib `json`
- Write-then-rename pattern gives atomic writes without WAL complexity
- Matches the existing research direction: the evidence pack is already a directory of digested artifacts with a manifest

**Weaknesses**:

- No built-in querying — finding "all runs that failed at validation" requires scanning directories
- No transaction isolation — partial directory states are possible if the process crashes mid-sequence (mitigated by write-then-rename per file)
- History ordering depends on filenames or a separate index file
- File count grows linearly with runs (not a concern for the first slice)

**Atomicity strategy**: Write-then-rename. Write each checkpoint to a `.tmp` sibling, then `os.replace()` to the final path. `os.replace()` is atomic on both POSIX and Windows (NTFS). This guarantees that each checkpoint file is either fully present or absent.

### Option B: SQLite with WAL mode

Definition: A single SQLite database per workspace or per run, storing checkpoints and events as rows.

**Strengths**:

- Atomic transactions across multiple related writes (checkpoint + events)
- Queryable — SQL makes cross-run analysis, filtering, and aggregation trivial
- WAL mode provides concurrent read/write without blocking
- Single file for the entire run history
- Built-in ordering via rowid or timestamp columns

**Weaknesses**:

- Not human-readable without a sqlite3 CLI or viewer
- Not git-friendly — binary file diffs are opaque
- Evidence pack assembly requires extracting rows and serializing to a portable format (likely JSON), adding a translation step
- Verifier would need sqlite3 to read checkpoint data, which couples the verifier to a storage implementation detail
- WAL mode creates additional `-wal` and `-shm` sidecar files that must travel with the database
- SQLite WAL mode has a known (rare) data-race bug in versions before 3.51.3, documented at <https://www.sqlite.org/wal.html#the_wal_reset_bug>
- Overkill for 12-16 records per run

### Option C: Hybrid (JSON files + SQLite index)

Definition: Write JSON checkpoint files for human readability and evidence assembly, plus maintain a SQLite index for querying.

**Assessment**: This doubles the persistence surface for the first slice without a real consumer for the querying capability. The first demo has one run. There is nothing to query across. The complexity cost is real (two persistence paths to keep in sync) and the benefit is theoretical.

**Verdict**: Overengineered for the first slice. Revisit if multi-run orchestration is added later.

### Decision: JSON files

**Select JSON files for the first-slice checkpoint store.**

The decisive factors:

1. **Evidence pack assembly**: The evidence pack is already a directory of digested artifacts with a JSON manifest. JSON checkpoint files are direct evidence artifacts. No extraction or translation step is needed.
2. **Verifier independence**: The independent verifier must read checkpoint data without depending on runtime internals. JSON files can be read with Python `json` and nothing else. SQLite would force the verifier to import sqlite3 and understand a schema.
3. **Human readability**: The demo audience should be able to inspect any checkpoint with `cat` or `jq`. This directly supports the research goal of making governance visible.
4. **Volume**: ~15-30 KB per run across ~15 files. SQLite's strengths (querying, concurrency, transaction batching) are irrelevant at this scale.
5. **Atomicity**: Write-then-rename via `os.replace()` provides per-file atomicity. The phase machine already transitions one phase at a time, so there is no multi-file transaction requirement.

**Reject SQLite for the first slice.** SQLite becomes the right choice if the project later adds multi-run orchestration, cross-run querying, or concurrent checkpoint writers. At that point, the persistence interface (`save_checkpoint`, `load_latest`, `append_event`, `list_history`) makes it straightforward to swap implementations behind the same API.

### Recommended checkpoint layout

```text
.taskos/
└── runs/
    └── {run_id}/
        ├── checkpoints/
        │   ├── 001_created.json
        │   ├── 002_policy_checked.json
        │   ├── 003_awaiting_approval.json
        │   ├── 004_executing.json
        │   ├── 005_validating.json
        │   ├── 006_recourse_pending.json
        │   ├── 007_repairing.json
        │   └── 008_completed.json
        ├── events/
        │   ├── evt_001_policy_decision.json
        │   ├── evt_002_approval_record.json
        │   ├── evt_003_validator_result_attempt_001.json
        │   ├── evt_004_recourse_event.json
        │   ├── evt_005_validator_result_attempt_002.json
        │   └── evt_006_final_outcome.json
        └── meta.json
```

**Naming convention**:

- Checkpoints: `{sequence}_{phase}.json` — three-digit zero-padded sequence ensures filesystem sort order matches execution order
- Events: `evt_{sequence}_{event_type}.json` — same ordering strategy
- `meta.json`: Run metadata including `run_id`, `contract_id`, `start_time`, `status`, and the current phase

**Run ID format**: ISO 8601 timestamp prefix plus short random suffix, e.g., `20260319T143022Z_a1b2c3`. This gives natural filesystem ordering by time and avoids collisions without requiring a global registry.

**Atomicity protocol**:

1. Serialize the checkpoint or event to a `bytes` buffer using `json.dumps(..., indent=2, sort_keys=True).encode("utf-8")`
2. Write to `{target_path}.tmp`
3. Call `os.replace("{target_path}.tmp", "{target_path}")` — atomic on POSIX and NTFS
4. The `meta.json` file is updated last so it always reflects the most recently committed phase

**Evidence pack integration**: When the runtime builds the evidence pack, it copies the checkpoint and event files directly into the pack directory and computes digests over them. No serialization translation is needed.

---

## Part 2: Testing strategy

### Analysis: What needs testing

The first slice has four packages plus shared fixtures:

| Package | Key testable units | Risk level |
| --- | --- | --- |
| `delegation_schemas` | Schema loading, digest computation, Pydantic model validation | Low — deterministic pure functions |
| `contract_studio` | Contract normalization, backend rendering | Low — deterministic transforms |
| `assurance_runtime` | Phase machine transitions, checkpoint persistence, policy checks, validator execution, recourse logic, approval gate, evidence pack assembly | **High** — this is the core of the demo |
| `independent_verifier` | Schema validation, digest verification, referential integrity, deterministic replay checks | Medium — must work independently of runtime |
| `shared_testkit` | Fixture loading, golden-file management | Low — support code |

### Testing framework: pytest

**Confirm pytest.** It is the standard testing framework for Python projects. No alternative is stronger for this use case:

- Native fixture system maps directly to the test harness needs (seeded demo fixtures, ephemeral work directories, checkpoint directories)
- Parametrize support allows testing multiple scenarios from the same test function
- `tmp_path` fixture provides clean temporary directories per test
- Plugin ecosystem includes `pytest-snapshot` / `syrupy` for snapshot testing
- `conftest.py` hierarchy matches the `uv` workspace package structure

**Configuration**: Add a `pyproject.toml` section or `pytest.ini` at the workspace root:

```toml
[tool.pytest.ini_options]
testpaths = ["packages"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
```

### Tier 1: Unit tests

Unit tests cover deterministic pure functions and validators. These run fast, have no I/O dependencies, and catch regressions immediately.

**Schema and model tests** (`delegation_schemas`):

- Load each JSON Schema file and validate it parses without errors
- Instantiate each Pydantic model with valid data and confirm round-trip serialization
- Instantiate each Pydantic model with known-invalid data and confirm `ValidationError`
- Verify digest computation produces expected SHA-256 for known inputs
- Verify schema registry resolves each schema by ID

**Validator tests** (`assurance_runtime`):

- `validate_explicit_permissions`: Pass a workflow YAML with `permissions: write-all` → expect failure finding
- `validate_explicit_permissions`: Pass a workflow YAML with `permissions: { contents: read }` → expect pass
- `validate_allowed_paths`: Pass a path inside the allowed set → expect pass
- `validate_allowed_paths`: Pass a path outside the allowed set → expect failure
- `parse_workflow_yaml`: Pass valid YAML → expect parsed structure
- `parse_workflow_yaml`: Pass malformed YAML → expect parse error finding

**Policy check tests** (`assurance_runtime`):

- If using OPA: test the Rego policy files with known input JSON and verify structured decisions
- If using a Python policy engine: test the policy function with valid and invalid request envelopes

**Contract normalization tests** (`contract_studio`):

- Normalize a valid plain-English task brief → expect canonical contract shape
- Normalize a brief with missing required fields → expect validation error

### Tier 2: Integration tests

Integration tests exercise the full phase machine flow using the seeded demo fixture. They are the most important tests for the first slice because they prove the governance loop end-to-end.

**Full phase-machine flow test**:

```python
def test_demo_workflow_hardening_full_flow(tmp_path, demo_contract, seed_fixture):
    """Run the complete seeded demo: policy check → approval → execute →
    validate (fail) → recourse → repair → revalidate (pass) → evidence pack."""
    # Arrange: copy seed fixture to ephemeral working directory
    # Act: run the phase machine with a mock executor and seeded approval
    # Assert: final phase is 'completed'
    # Assert: checkpoint directory contains expected files
    # Assert: evidence pack manifest references all expected artifacts
    # Assert: all digests in the manifest match recomputed digests
```

**Critical design decision — mock the LLM/executor, do not use a real model**:

The demo scenario is designed so the first candidate is **seeded** (a known-bad workflow with `permissions: write-all`). The runtime catches it with a deterministic validator. The recourse path produces a **seeded** repair (the known-good workflow with `contents: read`). This means:

- The executor in integration tests should be a **seeded mock** that returns the pre-built fixture candidates in order: first the bad candidate, then the good candidate
- No LLM call is needed for deterministic integration testing
- This keeps tests fast, free, repeatable, and offline

**Approval gate test**:

```python
def test_approval_gate_pauses_and_resumes(tmp_path, demo_contract, seed_fixture):
    """Verify the runtime pauses at awaiting_approval, persists state,
    and resumes correctly when approval is provided."""
    # Run until awaiting_approval
    # Assert: checkpoint shows awaiting_approval phase
    # Resume with approval_record
    # Assert: runtime continues to executing phase
```

**Recourse path test**:

```python
def test_validation_failure_triggers_recourse(tmp_path, demo_contract, seed_fixture):
    """Verify that a validation failure on attempt_001 triggers
    repair_and_revalidate recourse and produces attempt_002."""
    # Run with seeded bad candidate
    # Assert: recourse event is emitted
    # Assert: attempt_002 checkpoint exists
    # Assert: attempt_002 passes validation
```

**Checkpoint persistence test**:

```python
def test_checkpoints_survive_crash_simulation(tmp_path, demo_contract, seed_fixture):
    """Verify that a run can be resumed from the last persisted checkpoint
    after a simulated interruption."""
    # Run until policy_checked, then stop
    # Create a new controller instance, load_latest
    # Assert: loaded checkpoint is policy_checked
    # Resume and run to completion
```

### Tier 3: Evidence pack snapshot tests

Snapshot tests verify that the evidence pack output has a stable, expected structure. They catch unintended changes to the evidence format.

**Approach**: Use `syrupy` (preferred) or `pytest-snapshot` to capture the evidence pack manifest and compare against a stored golden snapshot.

```python
def test_evidence_pack_manifest_snapshot(tmp_path, demo_contract, seed_fixture, snapshot):
    """Verify the evidence pack manifest structure matches the golden snapshot."""
    # Run full flow with seeded mock
    # Build evidence pack
    # Normalize timestamps and run_id to stable placeholders
    # Assert: manifest matches snapshot
```

**What to snapshot**:

- The evidence manifest JSON structure (with timestamps and run IDs replaced by stable placeholders)
- The list of artifact filenames in the evidence pack
- The validator result structures (since these are deterministic for the seeded fixture)

**What NOT to snapshot**:

- Digest values (these should be verified by recomputation, not by snapshot comparison)
- Trace spans (these depend on timing and are not structurally stable)

### Tier 4: Verifier tests

The independent verifier is a separate package. Its tests must not import runtime internals.

**Known-good evidence pack fixture**:

- Produce a golden evidence pack from a successful demo run
- Store it in `packages/shared_testkit/fixtures/evidence_packs/good/`
- The verifier test loads this pack and asserts all checks pass

**Known-bad evidence pack fixtures**:

Create several targeted bad packs, each with exactly one defect:

| Fixture | Defect | Expected verifier finding |
| --- | --- | --- |
| `bad_digest/` | One artifact's digest is tampered | Digest mismatch on specific artifact |
| `bad_schema/` | Manifest is missing a required field | Schema validation error |
| `bad_referential_integrity/` | Manifest references a file not present in the pack | Missing artifact error |
| `bad_validator_replay/` | Validator result claims pass but packaged YAML still has `write-all` | Deterministic replay check fails |

**Verifier test structure**:

```python
@pytest.mark.parametrize("pack_name,expected_pass", [
    ("good", True),
    ("bad_digest", False),
    ("bad_schema", False),
    ("bad_referential_integrity", False),
    ("bad_validator_replay", False),
])
def test_verifier_on_fixture_packs(pack_name, expected_pass, fixture_packs_dir):
    """Verify the verifier produces correct pass/fail for each fixture pack."""
    pack_path = fixture_packs_dir / pack_name
    result = verify_evidence_pack(pack_path)
    assert result.passed == expected_pass
    if not expected_pass:
        assert len(result.findings) > 0
```

**Deterministic replay check tests**:

- Test that the verifier can replay the `validate_explicit_permissions` check against the packaged YAML artifact and compare against the packaged validator result
- Test that the verifier correctly identifies when a validator result does not match the replay output

### Shared test fixtures (`shared_testkit`)

The `shared_testkit` package should provide:

- **`demo_contract` fixture**: Loads the canonical demo contract JSON from `demo-fixtures/`
- **`seed_fixture` fixture**: Copies the seed workflow YAML to a `tmp_path` working directory
- **`expected_fixture` fixture**: Provides the expected repaired workflow for assertion comparison
- **`mock_executor` fixture**: Returns seeded candidates in order (bad first, good second)
- **`auto_approve` fixture**: Automatically approves at the approval gate for flow-through tests
- **`fixture_packs_dir` fixture**: Resolves the path to `shared_testkit/fixtures/evidence_packs/`

These should be registered via `conftest.py` or as pytest plugins so all packages can use them.

### Test execution plan

```text
# Run all tests
uv run pytest

# Run only unit tests (fast, no I/O)
uv run pytest -m unit

# Run integration tests
uv run pytest -m integration

# Run verifier tests only
uv run pytest packages/independent_verifier/

# Update snapshots after intentional format changes
uv run pytest --snapshot-update
```

Mark tests with `@pytest.mark.unit`, `@pytest.mark.integration`, or `@pytest.mark.snapshot` to enable selective execution.

---

## Executive recommendations

### Checkpoint persistence: Use JSON files with write-then-rename atomicity

- JSON files under `.taskos/runs/{run_id}/checkpoints/` and `.taskos/runs/{run_id}/events/`
- Three-digit zero-padded sequence prefixes for filesystem ordering
- `os.replace()` atomic write pattern per file
- `meta.json` updated last as the phase commit marker
- Direct copy into evidence packs with no serialization translation
- The persistence interface (`save_checkpoint`, `load_latest`, `append_event`, `list_history`) should be a protocol or ABC so SQLite can be swapped in later without changing consumers

### Testing strategy: Four-tier pytest approach

1. **Unit tests**: Validators, policy checks, schema loading, model serialization — fast, pure, deterministic
2. **Integration tests**: Full phase-machine flow with seeded mock executor and auto-approve fixtures — the most critical tier
3. **Snapshot tests**: Evidence pack manifest structure via `syrupy` — catches unintended format drift
4. **Verifier tests**: Known-good and known-bad evidence pack fixtures parametrized through `pytest.mark.parametrize` — proves verifier independence from runtime

### Key design principles

- **Mock the LLM, seed the candidates**: The demo is designed for deterministic testing. The executor mock returns pre-built fixtures. No live model calls in CI.
- **Verifier tests must not import runtime**: The verifier package depends only on `delegation_schemas`. Its tests use fixture packs, not runtime APIs.
- **Golden evidence packs are generated, not hand-written**: Run the demo once with the seeded mock, capture the output, store it as the golden fixture. Regenerate when the format changes intentionally.
- **`shared_testkit` centralizes fixtures**: All demo scenarios, contracts, seed files, and evidence pack fixtures live in one package reusable across all test suites.

## Discovered follow-on research

- Define the exact `meta.json` schema and determine whether it should be part of the `delegation_schemas` package
- Decide whether `syrupy` or `pytest-snapshot` is the better snapshot library (syrupy is more actively maintained and supports more serializers)
- Determine whether OPA policy tests should run in-process via a Python OPA evaluator or out-of-process via the OPA CLI
- Define the exact conftest.py hierarchy across the `uv` workspace packages

## Clarifying questions

None. Both research topics are fully resolvable from the existing research corpus plus standard Python ecosystem knowledge.
