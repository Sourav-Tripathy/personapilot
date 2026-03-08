from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from app.config import settings


@dataclass
class BolnaResult:
    agent_id: str | None = None
    call_id: str | None = None
    mode: str = "mock"  # "mock" | "live"


class BolnaClient:
    def __init__(self) -> None:
        self.base_url = settings.bolna_base_url.rstrip("/")
        self.api_key = settings.bolna_api_key
        self.webhook_url = settings.bolna_webhook_url
        self.agent_id = getattr(settings, "bolna_agent_id", None)
        self.from_phone_number = getattr(settings, "bolna_from_phone_number", None)

    def enabled(self) -> bool:
        return bool(self.api_key)

    async def create_agent_and_start_call(
        self, *, simulation_id: str, target_type: str, target_value: str, scenario: str
    ) -> BolnaResult:
        """Best-effort integration.

        The exact Bolna API shape can vary; this wrapper keeps the rest of the app stable.
        If `BOLNA_API_KEY` is not set, we return mock IDs so the platform can be tested locally.
        """

        if not self.enabled():
            return BolnaResult(
                agent_id=f"mock_agent_{simulation_id}",
                call_id=f"mock_call_{simulation_id}",
                mode="mock",
            )

        headers = {"Authorization": f"Bearer {self.api_key}"}

        if target_type != "phone":
            raise ValueError("Bolna live calling currently supports target_type=phone")

        # Bolna requires E.164 format for recipient_phone_number.
        recipient = target_value.strip()

        async with httpx.AsyncClient(timeout=60.0) as client:
            agent_id = self.agent_id
            if not agent_id:
                raise RuntimeError(
                    "Missing BOLNA_AGENT_ID. Create/configure an agent in Bolna dashboard and set BOLNA_AGENT_ID in backend/.env"
                )

            call_payload: dict[str, Any] = {
                "agent_id": agent_id,
                "recipient_phone_number": recipient,
                "user_data": {"simulation_id": simulation_id, "scenario": scenario},
            }
            if self.from_phone_number:
                call_payload["from_phone_number"] = self.from_phone_number

            call_resp = await client.post(
                "https://api.bolna.ai/call", headers=headers, json=call_payload
            )
            call_resp.raise_for_status()
            call_data = call_resp.json()
            execution_id = call_data.get("execution_id") or call_data.get("call_id")

        return BolnaResult(agent_id=agent_id, call_id=execution_id, mode="live")
