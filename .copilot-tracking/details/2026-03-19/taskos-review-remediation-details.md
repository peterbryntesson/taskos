---
description: "Detailed implementation guidance for remediating confirmed review issues in the taskos workspace"
---
<!-- markdownlint-disable-file -->
# Implementation Details: taskos Review Remediation

## Context Reference

Sources:
* Repository inspection on 2026-03-19
* `uv run pytest` validation run on 2026-03-19
* `uv run ruff check .` and `uv run ruff format --check .` validation run on 2026-03-19
* `uv build packages/contracts` wheel content inspection on 2026-03-19

## Implementation Phase 1: Repository Hygiene and Generated Artifact Control

### Step 1.1: Add root ignore rules for Python, pytest, build, and runtime output

Create a root `.gitignore` so the repository ignores common generated content.

Files:
* `.gitignore`

Add ignore coverage for at least these categories:
* Python bytecode and caches: `__pycache__/`, `*.py[cod]`
* Virtual environments: `.venv/`
* Pytest caches: `.pytest_cache/`
* Build output: `dist/`, `build/`, `*.egg-info/`
* Runtime output: `.taskos/`
* Platform or editor noise only if already consistent with repo usage

Success criteria:
* Fresh test runs and local package builds do not create new tracked byproducts

### Step 1.2: Remove tracked generated artifacts from the working tree and keep only source assets under version control

Remove generated artifacts that are already present in version control.

Files and paths to assess:
* `packages/**/__pycache__/`
* `tests/**/__pycache__/`
* Any generated build output under `dist/` if present

Guardrails:
* Do not remove source snapshots or intentional golden files such as Syrupy `.ambr` snapshots
* Keep fixture content and expected outputs that are part of the product behavior

Success criteria:
* The working tree no longer includes tracked bytecode or cache directories

### Step 1.3: Validate repository hygiene

Run a repository status check after the ignore and cleanup changes.

Expected result:
* Only intentional source or tracking-file changes remain

## Implementation Phase 2: Fix Contracts Schema Packaging at the Root Cause

### Step 2.1: Move schema access onto package-managed resources instead of repo-relative paths

The current loader uses a repo-relative filesystem path:
* `packages/contracts/src/taskos_contracts/schema_loader.py`

That is brittle for installed wheels because the built distribution omits the top-level `schemas/` directory. Fix the root cause by making schema loading package-resource based.

Preferred implementation direction:
* Place shipped schema assets under the importable package tree, for example within `taskos_contracts/schemas/`
* Load them via `importlib.resources` or an equivalent package-resource API
* Keep the public `load_schema`, `validate_instance`, and `list_schemas` functions stable unless a compatibility change is required

Design constraints:
* Avoid assuming the repository checkout layout at runtime
* Keep schema filenames stable for existing callers and tests

Success criteria:
* Schema access works from both editable installs and built distributions

### Step 2.2: Update build configuration so schema assets ship in wheels and sdists

Update packaging configuration for `taskos-contracts`.

Files:
* `packages/contracts/pyproject.toml`

Ensure the build backend includes schema assets in both wheel and sdist outputs. If the chosen approach relocates schemas under `src/taskos_contracts/`, make the build config explicit enough that accidental exclusion cannot recur.

Success criteria:
* Built wheel contents include the schema JSON files

### Step 2.3: Add or update tests that prove schema loading works from packaged artifacts

Extend tests so they catch packaging regressions.

Candidate files:
* `packages/contracts/tests/test_schemas.py`

Minimum coverage:
* Verify listed schemas are discoverable through the public loader API
* Verify a built artifact or installed package path can still load schemas without relying on repo-relative directories

Success criteria:
* A future omission of packaged schemas fails tests clearly

### Step 2.4: Validate distribution contents and runtime loading

Run build-time validation.

Commands:
* `uv build packages/contracts`

Manual verification:
* Inspect the wheel contents and confirm schema files ship with the package
* If practical, smoke test `load_schema()` against the built artifact path or a clean install target

## Implementation Phase 3: Restore the Declared Validation Toolchain

### Step 3.1: Add Ruff as a workspace development dependency or tool dependency in the root project

The root project declares Ruff configuration but does not currently make Ruff available to `uv run`.

Files:
* `pyproject.toml`

Implementation options:
* Preferred: add a root development dependency group that includes `ruff`
* Acceptable: add Ruff through the root project's dependency metadata if that is already how the workspace manages tools

Constraints:
* Keep the solution aligned with `uv` workspace conventions already used in the repo
* Do not add unrelated tooling churn

Success criteria:
* `uv run ruff check .` resolves the Ruff executable from the workspace environment

### Step 3.2: Update bootstrap or documentation comments only if required to keep the setup path explicit

If the dependency change alone is not obvious to maintainers, add a minimal supporting note in the most relevant existing file. Prefer not to create new documentation unless needed.

Candidate files:
* `pyproject.toml`
* Existing tracking artifacts if setup rationale belongs there instead of product docs

### Step 3.3: Validate lint and format commands

Run the declared validation commands.

Commands:
* `uv run ruff check .`
* `uv run ruff format --check .`

Expected result:
* Commands execute successfully
* Any surfaced violations are fixed as part of this remediation work if they are straightforward and in scope

### Step 3.4: Resolve repository Ruff violations required for clean validation

Now that Ruff is available, fix the repository lint and formatting violations that block the declared validation gates.

Files:
* Any repository files reported by `uv run ruff check .`
* Any repository files reported by `uv run ruff format --check .`

Execution guidance:
* Prefer Ruff's automated fixes where they are safe and reduce churn
* Keep changes scoped to validation compliance rather than opportunistic refactors
* Preserve existing behavior and avoid changing public APIs unless a lint fix requires it
* Be careful around files with active local modifications; integrate with the current state rather than resetting anything

Success criteria:
* `uv run ruff check .` passes
* `uv run ruff format --check .` passes

## Implementation Phase 4: Final Validation and Tracking Closeout

### Step 4.1: Run the targeted full validation pass

Run the main repository validation after all fixes land.

Commands:
* `uv run pytest`
* `uv run ruff check .`
* `uv run ruff format --check .`
* `uv build packages/contracts`

Expected result:
* Tests continue to pass
* Lint and format gates pass
* Contracts packaging produces a valid distribution with schemas included

### Step 4.2: Update planning and change-tracking artifacts to reflect the completed remediation work

Update the new remediation tracking artifacts during implementation.

Files:
* `.copilot-tracking/changes/2026-03-19/taskos-review-remediation-changes.md`
* `.copilot-tracking/plans/logs/2026-03-19/taskos-review-remediation-log.md`

Also reconcile the existing first-slice plan if the remediation work closes its open validation gap.

Candidate files:
* `.copilot-tracking/plans/2026-03-19/taskos-delegation-framework-plan.instructions.md`
* `.copilot-tracking/changes/2026-03-19/taskos-delegation-framework-changes.md`

### Step 4.3: Record any residual blockers or follow-on items

If any validation step still cannot pass cleanly, record the exact blocker, affected files, and required follow-on work instead of leaving the state implicit.

Expected result:
* Remaining risks are explicit and actionable