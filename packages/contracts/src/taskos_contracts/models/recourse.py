"""RecourseEvent Pydantic model wrapping the recourse-event JSON Schema."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RecourseEvent(BaseModel):
    model_config = ConfigDict(strict=True)

    event_id: str
    trigger: str
    action_taken: str
    attempt_number: int | None = None
    input_digest: str | None = None
    output_digest: str | None = None
    outcome: str
    details: str | None = None
    timestamp: datetime
