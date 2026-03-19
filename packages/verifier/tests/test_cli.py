"""Tests for the verifier CLI."""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner
from taskos_verifier.cli import main, verify_pack


class TestVerifyPack:
    def test_good_pack_passes(self, good_pack: Path) -> None:
        report = verify_pack(good_pack)
        assert report.overall_status == "pass"
        assert report.authenticity_status == "not_evaluated"

    def test_missing_manifest_fails(self, tmp_path: Path) -> None:
        report = verify_pack(tmp_path)
        assert report.overall_status == "fail"
        assert any(c.check_id == "manifest.load" for c in report.checks)

    def test_strict_mode_fails_on_skipped(self, good_pack: Path) -> None:
        report = verify_pack(good_pack, strict=True)
        has_skipped = any(c.status == "skipped" for c in report.checks)
        if has_skipped:
            assert report.overall_status == "fail"


class TestCli:
    def test_text_output(self, good_pack: Path) -> None:
        runner = CliRunner()
        result = runner.invoke(main, [str(good_pack), "--output", "text"])
        assert "Verification Report" in result.output

    def test_json_output(self, good_pack: Path) -> None:
        runner = CliRunner()
        result = runner.invoke(main, [str(good_pack), "--output", "json"])
        data = json.loads(result.output)
        assert "overall_status" in data
        assert "checks" in data

    def test_nonexistent_path(self) -> None:
        runner = CliRunner()
        result = runner.invoke(main, ["/nonexistent/path"])
        assert result.exit_code != 0
