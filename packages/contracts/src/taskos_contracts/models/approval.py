"""ApprovalRecord Pydantic model for recording human approval decisions."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ApprovalRecord(BaseModel):
    model_config = ConfigDict(strict=True)

    id: str
    approver: str
    approved_artifact_type: str
    approved_artifact_path: str
    approved_digest: str
    decision: str
    rationale: str
    timestamp: datetime
