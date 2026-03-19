"""Snapshot tests for evidence manifest structure — detects unintended schema drift."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from syrupy.assertion import SnapshotAssertion
from taskos_runtime.pipeline import run_pipeline
from taskos_testkit.fixtures import DEMO_CONTRACT_PATH, RECOURSE_RESPONSES


def _normalize_manifest(manifest: dict) -> dict:
    """Normalize dynamic fields in a manifest for deterministic snapshot comparison.

    Replaces timestamps, digests, UUIDs, and run_ids with stable placeholders.
    """
    text = json.dumps(manifest, indent=2, sort_keys=True)

    # Replace ISO timestamps (e.g. 2026-03-19T12:34:56.789000+00:00)
    text = re.sub(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[.\d]*(?:\+\d{2}:\d{2}|Z)?", "<TIMESTAMP>", text)

    # Replace sha256 digests
    text = re.sub(r"sha256:[a-f0-9]{64}", "sha256:<DIGEST>", text)
    text = re.sub(r'"[a-f0-9]{64}"', '"<DIGEST>"', text)

    # Replace UUIDs
    text = re.sub(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "<UUID>", text)

    # Replace run_id patterns (timestamp_hex)
    text = re.sub(r"\d{8}T\d{6}Z_[a-f0-9]{6}", "<RUN_ID>", text)
    text = re.sub(r"integration-\w+", "<RUN_ID>", text)

    return json.loads(text)


class TestEvidenceManifestSnapshots:
    """Snapshot tests capturing the evidence manifest JSON structure."""

    @pytest.mark.anyio
    async def test_recourse_manifest_structure(self, tmp_path: Path, snapshot: SnapshotAssertion) -> None:
        """Snapshot the manifest structure from a recourse pipeline run."""
        result = await run_pipeline(
            contract_path=DEMO_CONTRACT_PATH,
            responses=RECOURSE_RESPONSES,
            run_id="snapshot-recourse",
            auto_approve=True,
            checkpoint_dir=tmp_path,
        )

        assert result.outcome.status == "success"
        assert result.outcome.evidence_dir is not None

        evidence_dir = Path(result.outcome.evidence_dir)
        manifest = json.loads((evidence_dir / "manifest.json").read_text(encoding="utf-8"))

        normalized = _normalize_manifest(manifest)

        # Snapshot the keys and structure (not values)
        structure = _extract_structure(normalized)
        assert structure == snapshot

    @pytest.mark.anyio
    async def test_manifest_artifact_kinds(self, tmp_path: Path, snapshot: SnapshotAssertion) -> None:
        """Snapshot the set of artifact kinds produced by the recourse pipeline."""
        result = await run_pipeline(
            contract_path=DEMO_CONTRACT_PATH,
            responses=RECOURSE_RESPONSES,
            run_id="snapshot-kinds",
            auto_approve=True,
            checkpoint_dir=tmp_path,
        )

        evidence_dir = Path(result.outcome.evidence_dir)
        manifest = json.loads((evidence_dir / "manifest.json").read_text(encoding="utf-8"))

        artifact_kinds = sorted({a["kind"] for a in manifest["artifacts"]})
        assert artifact_kinds == snapshot


def _extract_structure(data: dict) -> dict:
    """Extract a structural fingerprint of a manifest — keys, types, and list lengths."""
    result = {}
    for key, value in sorted(data.items()):
        if isinstance(value, dict):
            result[key] = _extract_structure(value)
        elif isinstance(value, list):
            result[key] = f"list[{len(value)}]"
            if value and isinstance(value[0], dict):
                result[f"{key}[0]_keys"] = sorted(value[0].keys())
        else:
            result[key] = type(value).__name__
    return result
