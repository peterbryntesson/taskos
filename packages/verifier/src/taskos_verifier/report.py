"""Verification report models."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class CheckResult(BaseModel):
    model_config = ConfigDict(strict=True)

    check_id: str
    status: str  # "pass", "fail", "skipped"
    details: str


class VerificationReport(BaseModel):
    model_config = ConfigDict(strict=True)

    pack_path: str
    manifest_version: str | None = None
    task_id: str | None = None
    attempt_id: str | None = None
    checks: list[CheckResult]
    overall_status: str  # "pass" or "fail"
    authenticity_status: str = "not_evaluated"
