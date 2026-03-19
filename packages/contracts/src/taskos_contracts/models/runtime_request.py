"""RuntimeRequest Pydantic model wrapping the runtime-request JSON Schema."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ContractRef(BaseModel):
    model_config = ConfigDict(strict=True)

    contract_id: str
    contract_version: str


class InputArtifact(BaseModel):
    model_config = ConfigDict(strict=True)

    id: str
    path: str
    digest: str | None = None


class RuntimeRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    request_id: str
    contract_ref: ContractRef
    input_artifacts: list[InputArtifact]
    requested_backend: str
    risk_posture: str
    operator: str
    created_at: datetime
