"""EvidenceManifest Pydantic model wrapping the evidence-manifest JSON Schema."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EvidenceArtifact(BaseModel):
    model_config = ConfigDict(strict=True)

    id: str
    kind: str
    path: str
    digest: str


class ManifestContractRef(BaseModel):
    model_config = ConfigDict(strict=True)

    contract_id: str
    contract_version: str


class ManifestRequestRef(BaseModel):
    model_config = ConfigDict(strict=True)

    request_id: str


class EvidenceManifest(BaseModel):
    model_config = ConfigDict(strict=True)

    manifest_id: str
    manifest_version: str
    contract_version: str
    renderer_version: str
    runtime_version: str
    validator_versions: dict[str, str]
    policy_bundle_version: str
    contract_ref: ManifestContractRef
    request_ref: ManifestRequestRef
    artifacts: list[EvidenceArtifact]
    outcome: str
    created_at: datetime
