"""Fixtures for studio package tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from taskos_contracts.models.contract import TaskContract

DEMO_FIXTURES_DIR = Path(__file__).resolve().parent.parent.parent.parent / "demo-fixtures"


@pytest.fixture
def demo_contract_path() -> Path:
    return DEMO_FIXTURES_DIR / "github-actions" / "workflow-hardening" / "contract.json"


@pytest.fixture
def demo_contract_data(demo_contract_path: Path) -> dict:
    with open(demo_contract_path, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def demo_contract(demo_contract_path: Path) -> TaskContract:
    return TaskContract.model_validate_json(demo_contract_path.read_bytes())
