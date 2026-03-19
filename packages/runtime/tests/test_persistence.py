"""Tests for JSON checkpoint persistence."""

from __future__ import annotations

import json
from pathlib import Path

from taskos_runtime.persistence import (
    ensure_run_directory,
    load_checkpoint,
    load_meta,
    write_checkpoint,
    write_event,
    write_meta,
)


class TestPersistence:
    def test_write_and_load_checkpoint(self, tmp_path: Path) -> None:
        data = {"phase": "policy_check", "status": "complete"}
        path = write_checkpoint(tmp_path, seq=1, phase="policy_check", data=data)
        assert path.exists()
        assert path.name == "001_policy_check.json"
        loaded = load_checkpoint(tmp_path, seq=1, phase="policy_check")
        assert loaded == data

    def test_write_event(self, tmp_path: Path) -> None:
        data = {"event_type": "approval", "decision": "approve"}
        path = write_event(tmp_path, seq=1, event_type="approval", data=data)
        assert path.exists()
        assert path.name == "evt_001_approval.json"
        content = json.loads(path.read_bytes())
        assert content == data

    def test_write_and_load_meta(self, tmp_path: Path) -> None:
        meta = {"run_id": "test-run", "current_phase": "execute"}
        write_meta(tmp_path, meta)
        loaded = load_meta(tmp_path)
        assert loaded == meta

    def test_directory_structure_created(self, tmp_path: Path) -> None:
        ensure_run_directory(tmp_path)
        assert (tmp_path / "checkpoints").is_dir()
        assert (tmp_path / "events").is_dir()

    def test_checkpoint_json_is_sorted_indented(self, tmp_path: Path) -> None:
        data = {"z_key": 1, "a_key": 2}
        path = write_checkpoint(tmp_path, seq=0, phase="test", data=data)
        raw = path.read_text(encoding="utf-8")
        parsed = json.loads(raw)
        # Keys should be sorted
        keys = list(parsed.keys())
        assert keys == sorted(keys)
        # Should be indented (multi-line)
        assert "\n" in raw

    def test_load_nonexistent_checkpoint_returns_none(self, tmp_path: Path) -> None:
        ensure_run_directory(tmp_path)
        assert load_checkpoint(tmp_path, seq=99, phase="nonexistent") is None

    def test_load_nonexistent_meta_returns_none(self, tmp_path: Path) -> None:
        assert load_meta(tmp_path) is None
