"""Shared test fixtures for the taskos framework — contracts, responses, and helpers."""

from __future__ import annotations

from pathlib import Path

from taskos_contracts.models import TaskContract

DEMO_CONTRACT_PATH = Path("demo-fixtures/github-actions/workflow-hardening/contract.json")

SEED_WORKFLOW = """\
name: CI
on:
  pull_request:
    branches: [main]
permissions: write-all
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run checks
        run: echo "Running checks..."
"""

EXPECTED_WORKFLOW = """\
name: CI
on:
  pull_request:
    branches: [main]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run checks
        run: echo "Running checks..."
"""

# Seeded responses: attempt 1 → bad (write-all still present), attempt 2 → good (explicit permissions)
BAD_RESPONSE = {
    "workflow_content": SEED_WORKFLOW,
    "repaired_file_path": ".github/workflows/demo-ci.yml",
    "permissions_applied": {},
    "modified_files": [".github/workflows/demo-ci.yml"],
}

GOOD_RESPONSE = {
    "workflow_content": EXPECTED_WORKFLOW,
    "repaired_file_path": ".github/workflows/demo-ci.yml",
    "permissions_applied": {"contents": "read"},
    "modified_files": [".github/workflows/demo-ci.yml"],
}

RECOURSE_RESPONSES = [BAD_RESPONSE, GOOD_RESPONSE]
SUCCESS_RESPONSES = [GOOD_RESPONSE]


def load_demo_contract() -> TaskContract:
    """Load the demo contract from the fixture file."""
    return TaskContract.model_validate_json(DEMO_CONTRACT_PATH.read_bytes())
