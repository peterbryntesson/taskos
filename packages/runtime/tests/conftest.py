"""Test fixtures and shared helpers for runtime tests."""

from __future__ import annotations

from pathlib import Path

import pytest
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


@pytest.fixture
def demo_contract() -> TaskContract:
    """Load the demo contract from the fixture file."""
    raw_json = DEMO_CONTRACT_PATH.read_bytes()
    return TaskContract.model_validate_json(raw_json)


@pytest.fixture
def seed_workflow() -> str:
    return SEED_WORKFLOW


@pytest.fixture
def expected_workflow() -> str:
    return EXPECTED_WORKFLOW
