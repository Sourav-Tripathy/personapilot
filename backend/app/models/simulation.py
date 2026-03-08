from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class PersonaType(str, Enum):
    SNEHA_BANSAL = "sneha_bansal"


class SimulationStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class TargetType(str, Enum):
    PHONE = "phone"
    URL = "url"


class CreateSimulationRequest(BaseModel):
    target_type: TargetType
    target_value: str = Field(..., description="Phone number or URL to test")
    scenario: Literal["sales_demo", "support_call", "onboarding"]
    notes: str | None = None


class SimulationResponse(BaseModel):
    simulation_id: str
    persona_name: str
    target_type: TargetType
    target_value: str
    scenario: str
    status: SimulationStatus
    created_at: datetime
    bolna_agent_id: str | None = None
    bolna_call_id: str | None = None
    message: str | None = None


class LiveMetrics(BaseModel):
    current_duration: int = 0
    live_frustration_score: int = Field(0, ge=0, le=100)
    last_event: str | None = None


class SimulationDetail(BaseModel):
    simulation_id: str
    persona_name: str
    target_type: TargetType
    target_value: str
    scenario: str
    status: SimulationStatus
    created_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None
    bolna_agent_id: str | None = None
    bolna_call_id: str | None = None
    outcome: dict[str, Any] | None = None
    metrics: dict[str, Any] | None = None
    live: LiveMetrics | None = None
