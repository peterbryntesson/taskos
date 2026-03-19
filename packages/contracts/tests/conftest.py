"""Fixtures for contracts package tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

SCHEMAS_DIR = Path(__file__).resolve().parent.parent / "schemas"
DEMO_FIXTURES_DIR = Path(__file__).resolve().parent.parent.parent.parent / "demo-fixtures"


@pytest.fixture
def schemas_dir() -> Path:
    return SCHEMAS_DIR


@pytest.fixture
def demo_contract_path() -> Path:
    return DEMO_FIXTURES_DIR / "github-actions" / "workflow-hardening" / "contract.json"


@pytest.fixture
def demo_contract(demo_contract_path: Path) -> dict:
    with open(demo_contract_path, encoding="utf-8") as f:
        return json.load(f)
