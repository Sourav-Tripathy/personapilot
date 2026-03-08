from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from app.database import get_db
from app.models.simulation import (
    CreateSimulationRequest,
    SimulationDetail,
    SimulationResponse,
)
from app.services.analytics import FrustrationAnalyzer
from app.services.bolna_client import BolnaClient, BolnaResult
from app.utils.ids import new_simulation_id


router = APIRouter(prefix="/api/v1/simulations", tags=["simulations"])


@router.get("")
async def list_simulations(limit: int = 50) -> list[dict]:
    db = get_db()
    cur = (
        db.simulations.find({}, {"_id": 0})
        .sort("created_at", -1)
        .limit(max(1, min(limit, 200)))
    )
    return [doc async for doc in cur]


@router.post("")
async def create_simulation(req: CreateSimulationRequest) -> SimulationResponse:
    db = get_db()
    sim_id = new_simulation_id()
    now = datetime.now(timezone.utc)

    doc = {
        "simulation_id": sim_id,
        "persona_name": "sneha_bansal",
        "target_type": req.target_type.value,
        "target_value": req.target_value,
        "scenario": req.scenario,
        "notes": req.notes,
        "status": "pending",
        "created_at": now,
        "started_at": None,
        "completed_at": None,
        "bolna_agent_id": None,
        "bolna_call_id": None,
        "outcome": None,
        "metrics": None,
    }

    await db.simulations.insert_one(doc)

    bolna = BolnaClient()

    # If you set BOLNA_API_KEY, we treat Bolna as required and surface errors.
    result: BolnaResult
    try:
        result = await bolna.create_agent_and_start_call(
            simulation_id=sim_id,
            target_type=req.target_type.value,
            target_value=req.target_value,
            scenario=req.scenario,
        )
    except Exception as e:
        await db.simulations.update_one(
            {"simulation_id": sim_id},
            {
                "$set": {
                    "status": "failed",
                    "completed_at": now,
                    "outcome": {"completed": False, "error": str(e)},
                }
            },
        )
        raise HTTPException(status_code=502, detail=f"Bolna error: {e}")

    await db.simulations.update_one(
        {"simulation_id": sim_id},
        {
            "$set": {
                "bolna_agent_id": result.agent_id,
                "bolna_call_id": result.call_id,
                "status": "pending",
                "started_at": None,
            }
        },
    )

    await db.events.insert_one(
        {
            "simulation_id": sim_id,
            "event_type": "bolna_call_queued",
            "timestamp": now,
            "sequence_number": 1,
            "data": {
                "mode": getattr(result, "mode", "live"),
                "bolna_agent_id": result.agent_id,
                "bolna_call_id": result.call_id,
            },
        }
    )

    return SimulationResponse(
        simulation_id=sim_id,
        persona_name="sneha_bansal",
        target_type=req.target_type,
        target_value=req.target_value,
        scenario=req.scenario,
        status="pending",
        created_at=now,
        bolna_agent_id=result.agent_id,
        bolna_call_id=result.call_id,
        message="Simulation queued on Bolna.",
    )


@router.get("/{simulation_id}")
async def get_simulation(simulation_id: str) -> SimulationDetail:
    db = get_db()
    sim = await db.simulations.find_one({"simulation_id": simulation_id}, {"_id": 0})
    if not sim:
        raise HTTPException(status_code=404, detail="Simulation not found")

    # Live metrics are derived from event stream
    events = [
        e
        async for e in db.events.find(
            {"simulation_id": simulation_id}, {"_id": 0}
        ).sort("sequence_number", 1)
    ]
    analyzer = FrustrationAnalyzer()
    score = analyzer.calculate_live_score(events)
    last_event = events[-1]["event_type"] if events else None

    started_at = sim.get("started_at")
    now = datetime.now(timezone.utc)
    current_duration = 0
    if started_at and sim.get("status") in ("running", "completed"):
        # Mongo can store naive datetimes depending on client settings.
        # Normalize to UTC-aware so subtraction is safe.
        if getattr(started_at, "tzinfo", None) is None:
            started_at = started_at.replace(tzinfo=timezone.utc)
        current_duration = int((now - started_at).total_seconds())

    sim["live"] = {
        "current_duration": current_duration,
        "live_frustration_score": score,
        "last_event": last_event,
    }
    return SimulationDetail(**sim)


@router.get("/{simulation_id}/events")
async def get_events(simulation_id: str) -> list[dict]:
    db = get_db()
    return [
        e
        async for e in db.events.find(
            {"simulation_id": simulation_id}, {"_id": 0}
        ).sort("sequence_number", 1)
    ]


@router.get("/{simulation_id}/transcript")
async def get_transcript(simulation_id: str) -> list[dict]:
    db = get_db()
    return [
        t
        async for t in db.transcripts.find(
            {"simulation_id": simulation_id}, {"_id": 0}
        ).sort("turn_number", 1)
    ]


@router.get("/{simulation_id}/report")
async def get_report(simulation_id: str) -> dict:
    db = get_db()
    sim = await db.simulations.find_one({"simulation_id": simulation_id}, {"_id": 0})
    if not sim:
        raise HTTPException(status_code=404, detail="Simulation not found")

    events = [
        e
        async for e in db.events.find(
            {"simulation_id": simulation_id}, {"_id": 0}
        ).sort("sequence_number", 1)
    ]
    transcript = [
        t
        async for t in db.transcripts.find(
            {"simulation_id": simulation_id}, {"_id": 0}
        ).sort("turn_number", 1)
    ]

    analyzer = FrustrationAnalyzer()
    score = analyzer.calculate_live_score(events)
    friction_points = analyzer.identify_friction_points(transcript)

    # Store friction points (idempotent-ish: clear and reinsert)
    await db.friction_points.delete_many({"simulation_id": simulation_id})
    if friction_points:
        await db.friction_points.insert_many(
            [{**fp, "simulation_id": simulation_id} for fp in friction_points]
        )

    executive_summary = "Simulation in progress. Report will finalize when call ends."
    if sim.get("status") == "completed":
        executive_summary = (
            sim.get("outcome", {}).get("summary")
            or "Simulation completed. Review key friction points."
        )
    elif sim.get("status") == "failed":
        executive_summary = "Simulation failed. Check events/outcome for details."

    # Build a small timeline from events
    timeline = []
    for ev in events[-10:]:
        timeline.append(
            {
                "time": ev.get("timestamp"),
                "event": ev.get("event_type"),
                "score": analyzer.calculate_live_score(events[: events.index(ev) + 1]),
            }
        )

    key_insights = []
    if any(fp.get("type") == "hold_music" for fp in friction_points):
        key_insights.append("Hold or music cues caused frustration spike")
    if any(fp.get("type") == "jargon" for fp in friction_points):
        key_insights.append(
            "Jargon detection suggests agent messaging is too technical"
        )
    if not key_insights:
        key_insights.append("No major friction markers detected yet")

    recommendations = [
        "Lead with pricing/ROI within 60 seconds for VP personas",
        "Avoid putting the caller on hold; if necessary, explain and keep under 15s",
        "Use simple, non-technical language and confirm understanding",
    ]

    return {
        "simulation_id": simulation_id,
        "executive_summary": executive_summary,
        "frustration_score": score,
        "frustration_timeline": timeline,
        "key_insights": key_insights,
        "recommendations": recommendations,
        "friction_points": friction_points,
        "transcript": transcript,
    }
