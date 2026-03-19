"""JSON checkpoint persistence under .taskos/runs/{run_id}/."""

from __future__ import annotations

import json
import os
import uuid
from datetime import UTC, datetime
from pathlib import Path


def ensure_run_directory(checkpoint_dir: Path) -> None:
    """Create the standard run directory structure."""
    (checkpoint_dir / "checkpoints").mkdir(parents=True, exist_ok=True)
    (checkpoint_dir / "events").mkdir(parents=True, exist_ok=True)


def generate_run_id() -> str:
    """Generate a run ID as ISO 8601 timestamp + short random suffix."""
    ts = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    suffix = uuid.uuid4().hex[:6]
    return f"{ts}_{suffix}"


def write_checkpoint(checkpoint_dir: Path, seq: int, phase: str, data: dict) -> Path:
    """Write a checkpoint file with write-then-rename atomicity.

    File pattern: {seq:03d}_{phase}.json
    """
    ensure_run_directory(checkpoint_dir)
    filename = f"{seq:03d}_{phase}.json"
    target = checkpoint_dir / "checkpoints" / filename
    tmp = target.with_suffix(".tmp")

    content = json.dumps(data, indent=2, sort_keys=True).encode("utf-8")
    tmp.write_bytes(content)
    os.replace(str(tmp), str(target))

    return target


def write_event(checkpoint_dir: Path, seq: int, event_type: str, data: dict) -> Path:
    """Write an event file with write-then-rename atomicity.

    File pattern: evt_{seq:03d}_{event_type}.json
    """
    ensure_run_directory(checkpoint_dir)
    filename = f"evt_{seq:03d}_{event_type}.json"
    target = checkpoint_dir / "events" / filename
    tmp = target.with_suffix(".tmp")

    content = json.dumps(data, indent=2, sort_keys=True).encode("utf-8")
    tmp.write_bytes(content)
    os.replace(str(tmp), str(target))

    return target


def write_meta(checkpoint_dir: Path, meta: dict) -> Path:
    """Write meta.json as the phase commit marker — written last."""
    ensure_run_directory(checkpoint_dir)
    target = checkpoint_dir / "meta.json"
    tmp = target.with_suffix(".tmp")

    content = json.dumps(meta, indent=2, sort_keys=True).encode("utf-8")
    tmp.write_bytes(content)
    os.replace(str(tmp), str(target))

    return target


def load_checkpoint(checkpoint_dir: Path, seq: int, phase: str) -> dict | None:
    """Load a checkpoint file by sequence and phase name."""
    filename = f"{seq:03d}_{phase}.json"
    target = checkpoint_dir / "checkpoints" / filename
    if target.exists():
        return json.loads(target.read_bytes())
    return None


def load_meta(checkpoint_dir: Path) -> dict | None:
    """Load meta.json for a run."""
    target = checkpoint_dir / "meta.json"
    if target.exists():
        return json.loads(target.read_bytes())
    return None
