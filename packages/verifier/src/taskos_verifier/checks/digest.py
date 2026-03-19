"""Digest recomputation and integrity verification checks."""

from __future__ import annotations

import hashlib
from pathlib import Path

from taskos_verifier.report import CheckResult


def _compute_sha256(file_path: Path) -> str:
    """Compute the SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def run_digest_checks(pack_path: Path, manifest: dict) -> list[CheckResult]:
    """Verify SHA-256 digests for all artifacts that declare one."""
    results: list[CheckResult] = []

    for artifact in manifest.get("artifacts", []):
        artifact_id = artifact.get("id", "unknown")
        declared_digest = artifact.get("digest")
        relative_path = artifact.get("path")
        check_id = f"digest.{artifact_id}"

        if not declared_digest:
            results.append(CheckResult(check_id=check_id, status="skipped", details="No digest declared."))
            continue

        if not relative_path:
            results.append(CheckResult(check_id=check_id, status="fail", details="No path declared for artifact."))
            continue

        artifact_path = pack_path / relative_path
        if not artifact_path.exists():
            results.append(
                CheckResult(check_id=check_id, status="fail", details=f"Artifact file not found: {relative_path}")
            )
            continue

        actual_digest = _compute_sha256(artifact_path)
        # Normalize declared_digest: strip algorithm prefix if present (e.g. "sha256:abc..." → "abc...")
        normalized_declared = declared_digest.split(":", 1)[-1] if ":" in declared_digest else declared_digest
        if actual_digest == normalized_declared:
            results.append(CheckResult(check_id=check_id, status="pass", details="Digest matches."))
        else:
            results.append(
                CheckResult(
                    check_id=check_id,
                    status="fail",
                    details=f"Digest mismatch: expected {declared_digest}, got {actual_digest}",
                )
            )

    return results
