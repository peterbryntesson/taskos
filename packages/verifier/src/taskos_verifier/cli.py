"""Click-based CLI for the independent verifier."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from taskos_verifier.checks.digest import run_digest_checks
from taskos_verifier.checks.referential import run_referential_checks
from taskos_verifier.checks.replay import run_replay_checks
from taskos_verifier.checks.schema import run_schema_checks
from taskos_verifier.report import CheckResult, VerificationReport


def _load_manifest(pack_path: Path) -> dict | None:
    """Load manifest.json from the evidence pack directory."""
    manifest_path = pack_path / "manifest.json"
    if not manifest_path.exists():
        return None
    with open(manifest_path, encoding="utf-8") as f:
        return json.load(f)


def _determine_exit_code(report: VerificationReport) -> int:
    """Determine CLI exit code from the verification report.

    Returns:
        0 — all checks pass
        1 — integrity failure (digest or referential)
        2 — deterministic replay failure
    """
    if report.overall_status == "pass":
        return 0
    integrity_ids = {"digest.", "referential.", "schema."}
    replay_ids = {"replay."}
    has_integrity_failure = False
    has_replay_failure = False
    for check in report.checks:
        if check.status == "fail":
            prefix = check.check_id.split(".")[0] + "."
            if prefix in replay_ids:
                has_replay_failure = True
            elif prefix in integrity_ids:
                has_integrity_failure = True
    if has_integrity_failure:
        return 1
    if has_replay_failure:
        return 2
    return 1


def _format_text(report: VerificationReport) -> str:
    """Format report as human-readable text."""
    lines: list[str] = []
    lines.append(f"Verification Report: {report.pack_path}")
    lines.append(f"  Manifest version : {report.manifest_version or 'N/A'}")
    lines.append(f"  Overall status   : {report.overall_status}")
    lines.append(f"  Authenticity     : {report.authenticity_status}")
    lines.append("")
    for check in report.checks:
        marker = "PASS" if check.status == "pass" else ("SKIP" if check.status == "skipped" else "FAIL")
        lines.append(f"  [{marker}] {check.check_id}: {check.details}")
    return "\n".join(lines)


def verify_pack(pack_path: Path, strict: bool = False) -> VerificationReport:
    """Run all verification checks on an evidence pack and return a report."""
    checks: list[CheckResult] = []

    manifest = _load_manifest(pack_path)
    if manifest is None:
        checks.append(
            CheckResult(check_id="manifest.load", status="fail", details="manifest.json not found in evidence pack")
        )
        return VerificationReport(
            pack_path=str(pack_path),
            checks=checks,
            overall_status="fail",
        )

    manifest_version = manifest.get("manifest_version")

    # Phase 1: Schema validation
    checks.extend(run_schema_checks(pack_path, manifest))

    # Phase 2: Digest integrity
    checks.extend(run_digest_checks(pack_path, manifest))

    # Phase 3: Referential integrity
    checks.extend(run_referential_checks(pack_path, manifest))

    # Phase 4: Deterministic replay
    checks.extend(run_replay_checks(pack_path, manifest))

    failed = any(c.status == "fail" for c in checks)
    if strict:
        failed = failed or any(c.status == "skipped" for c in checks)

    return VerificationReport(
        pack_path=str(pack_path),
        manifest_version=manifest_version,
        checks=checks,
        overall_status="fail" if failed else "pass",
    )


@click.command()
@click.argument("evidence_pack_path", type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path))
@click.option("--output", "output_format", type=click.Choice(["json", "text"]), default="text", help="Output format.")
@click.option("--strict", is_flag=True, default=False, help="Treat skipped checks as failures.")
def main(evidence_pack_path: Path, output_format: str, strict: bool) -> None:
    """Verify an evidence pack for integrity and deterministic replay.

    EVIDENCE_PACK_PATH is the path to the evidence pack directory.
    """
    report = verify_pack(evidence_pack_path, strict=strict)

    if output_format == "json":
        click.echo(report.model_dump_json(indent=2))
    else:
        click.echo(_format_text(report))

    sys.exit(_determine_exit_code(report))
