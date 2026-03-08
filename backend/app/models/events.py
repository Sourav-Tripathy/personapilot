from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class WebhookEvent(BaseModel):
    simulation_id: str
    event_type: str
    timestamp: datetime
    sequence_number: int
    data: dict[str, Any] = {}


class TranscriptTurn(BaseModel):
    simulation_id: str
    turn_number: int
    speaker: str
    text: str
    timestamp: datetime
    sentiment: str | None = None
    hinglish_detected: bool | None = None
    keywords: list[str] = []
