from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class TimelinePoint:
    time: str
    event: str
    score: int


class FrustrationAnalyzer:
    def __init__(self) -> None:
        self.keywords = {
            "high_impatience": [
                "arre",
                "jaldi",
                "time waste",
                "bas karo",
                "kaafi ho gaya",
            ],
            "demand_escalation": [
                "manager",
                "supervisor",
                "baat karo",
                "tumse nahi hoga",
            ],
            "pricing_pressure": ["kitna", "paisa", "rate", "discount", "mehnga"],
            "confusion": ["samajh nahi", "kya bol rahe", "repeat karo"],
        }

    def calculate_live_score(self, events: list[dict]) -> int:
        score = 0
        for ev in events:
            et = ev.get("event_type") or ev.get("type")
            data = ev.get("data") or {}

            if et in ("frustration_expressed", "express_frustration"):
                level = (data.get("level") or "").lower()
                if level == "mild":
                    score += 5
                elif level == "moderate":
                    score += 15
                elif level == "severe":
                    score += 30
                elif level == "critical":
                    score += 50
                else:
                    score += 10

            elif et in ("escalation_requested", "request_manager"):
                score += 25

            elif et in ("hold_music_started",):
                score += 20

            elif et in ("interruption",):
                score += 10

            elif et in ("roi_question", "evaluate_roi"):
                score += 5

        return min(score, 100)

    def identify_friction_points(self, transcript: list[dict]) -> list[dict]:
        points: list[dict] = []
        for turn in transcript:
            text = (turn.get("text") or "").strip()
            if not text:
                continue

            lower = text.lower()
            if self._is_jargon(lower):
                points.append(
                    {
                        "timestamp": turn.get("timestamp")
                        or datetime.utcnow().isoformat() + "Z",
                        "severity": "medium",
                        "type": "jargon",
                        "transcript_excerpt": text[:140],
                        "emotion_before": "neutral",
                        "emotion_after": "frustrated",
                        "time_into_call_seconds": 0,
                    }
                )

            if "hold" in lower or "music" in lower:
                points.append(
                    {
                        "timestamp": turn.get("timestamp")
                        or datetime.utcnow().isoformat() + "Z",
                        "severity": "high",
                        "type": "hold_music",
                        "transcript_excerpt": text[:140],
                        "emotion_before": "neutral",
                        "emotion_after": "frustrated",
                        "time_into_call_seconds": 0,
                    }
                )
        return points

    def _is_jargon(self, text_lower: str) -> bool:
        jargon_markers = [
            "synergy",
            "leverage",
            "omnichannel",
            "paradigm",
            "stakeholders",
            "kpi",
            "asap",
        ]
        return any(j in text_lower for j in jargon_markers)
