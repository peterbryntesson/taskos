"""Integration test configuration and shared fixtures."""

from __future__ import annotations

import pytest
from taskos_contracts.models import TaskContract
from taskos_runtime.executor import reset_executor
from taskos_runtime.policy.engine import reset_default_engine
from taskos_testkit.fixtures import (
    load_demo_contract,
)


@pytest.fixture
def demo_contract() -> TaskContract:
    """Load the demo contract from the fixture file."""
    return load_demo_contract()


@pytest.fixture(autouse=True)
def _reset_singletons():
    """Reset global singletons before and after each test."""
    reset_default_engine()
    reset_executor()
    yield
    reset_default_engine()
    reset_executor()
