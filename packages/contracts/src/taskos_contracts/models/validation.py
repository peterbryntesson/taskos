"""ValidatorResult Pydantic model wrapping the validator-result JSON Schema."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class Finding(BaseModel):
    model_config = ConfigDict(strict=True)

    severity: str
    message: str
    path: str | None = None
    rule_id: str | None = None


class ValidatorResult(BaseModel):
    model_config = ConfigDict(strict=True)

    validator_id: str
    validator_type: str
    status: str
    findings: list[Finding]
    target: str | None = None
    executed_at: datetime | None = None
