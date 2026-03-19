"""Policy decision models and PolicyEngine protocol."""

from __future__ import annotations

from enum import StrEnum
from typing import Any, Protocol

from pydantic import BaseModel, ConfigDict


class Decision(StrEnum):
    ALLOW = "allow"
    DENY = "deny"


class Obligation(BaseModel):
    model_config = ConfigDict(strict=True)

    action: str
    description: str
    target: str


class PolicyResult(BaseModel):
    model_config = ConfigDict(strict=True)

    decision: Decision
    violations: list[str]
    obligations: list[Obligation]
    policy_id: str
    policy_version: str


class PolicyEngine(Protocol):
    """Protocol for policy engine implementations.

    Any class that implements this protocol can serve as a policy engine
    without inheritance.
    """

    def evaluate(self, policy_id: str, input_data: dict[str, Any]) -> PolicyResult: ...
