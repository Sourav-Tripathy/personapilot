from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter

from app.database import get_db


router = APIRouter(prefix="/webhook", tags=["webhooks"])


def _dump_bolna_payload(*, kind: str, payload: dict) -> None:
    """Debug aid: persist raw Bolna webhook JSON to disk.

    Writes into the same directory as this module so you can inspect real payload
    shapes and adjust extraction logic safely.
    """

    try:
        base_dir = Path(__file__).resolve().parent
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        dump_path = base_dir / f"bolna_webhook_{kind}_{ts}_{uuid4().hex[:8]}.json"
        with dump_path.open("w", encoding="utf-8") as f:
            json.dump(
                {
                    "received_at": datetime.now(timezone.utc).isoformat(),
                    "kind": kind,
                    "payload": payload,
                },
                f,
                ensure_ascii=True,
                indent=2,
                default=str,
            )
    except Exception:
        # Never fail the webhook due to debug logging.
        return


def _extract_simulation_id_from_execution(payload: dict) -> str | None:
    # Bolna webhook payload matches Get Execution API. Custom variables are in `context_details`.
    ctx = payload.get("context_details") or {}
    if isinstance(ctx, dict):
        # Common shapes observed in real payloads
        sim_id = ctx.get("simulation_id")
        if isinstance(sim_id, str) and sim_id:
            return sim_id

        recipient_data = ctx.get("recipient_data") or {}
        if isinstance(recipient_data, dict):
            sim_id = recipient_data.get("simulation_id")
            if isinstance(sim_id, str) and sim_id:
                return sim_id
            # sometimes nested
            user_data = (
                recipient_data.get("user_data")
                or recipient_data.get("user")
                or recipient_data.get("context")
                or {}
            )
            if isinstance(user_data, dict):
                sim_id = user_data.get("simulation_id")
                if isinstance(sim_id, str) and sim_id:
                    return sim_id

        # older/alternate nesting
        user_data = ctx.get("user_data") or ctx.get("user") or {}
        if isinstance(user_data, dict):
            sim_id = user_data.get("simulation_id")
            if isinstance(sim_id, str) and sim_id:
                return sim_id

    # Fallback: allow passing simulation_id explicitly
    sim_id = payload.get("simulation_id")
    return sim_id if isinstance(sim_id, str) and sim_id else None


def _parse_dt(v) -> datetime:
    now = datetime.now(timezone.utc)
    if not isinstance(v, str) or not v:
        return now
    try:
        return datetime.fromisoformat(v.replace("Z", "+00:00"))
    except Exception:
        return now


async def _next_sequence(db, simulation_id: str) -> int:
    last = await db.events.find_one(
        {"simulation_id": simulation_id}, sort=[("sequence_number", -1)]
    )
    return int(last["sequence_number"]) + 1 if last else 1


@router.post("/bolna/call-status")
async def bolna_call_status(payload: dict) -> dict:
    """Handle call started/completed events from Bolna.

    Expected payload (flexible): { simulation_id, status, bolna_call_id?, timestamp? }
    """

    db = get_db()
    _dump_bolna_payload(kind="call_status", payload=payload)
    simulation_id = payload.get("simulation_id")
    if not isinstance(simulation_id, str) or not simulation_id:
        return {"ok": True, "ignored": True}
    status = (payload.get("status") or "").lower()
    ts = payload.get("timestamp")
    now = datetime.now(timezone.utc)
    timestamp = now
    if ts:
        try:
            timestamp = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except Exception:
            timestamp = now

    seq = await _next_sequence(db, simulation_id)
    await db.events.insert_one(
        {
            "simulation_id": simulation_id,
            "event_type": f"call_{status}" if status else "call_status",
            "timestamp": timestamp,
            "sequence_number": seq,
            "data": payload,
        }
    )

    if status == "started":
        await db.simulations.update_one(
            {"simulation_id": simulation_id},
            {"$set": {"status": "running", "started_at": timestamp}},
        )
    elif status in ("completed", "ended", "failed"):
        final_status = "completed" if status in ("completed", "ended") else "failed"
        await db.simulations.update_one(
            {"simulation_id": simulation_id},
            {
                "$set": {
                    "status": final_status,
                    "completed_at": timestamp,
                    "outcome": {"completed": final_status == "completed"},
                }
            },
        )

    return {"ok": True}


@router.post("/bolna/transcript")
async def bolna_transcript(payload: dict) -> dict:
    """Receive real-time transcript chunks from Bolna.

    Expected payload (flexible): { simulation_id, speaker, text, timestamp?, turn_number? }
    """

    db = get_db()
    _dump_bolna_payload(kind="transcript", payload=payload)
    simulation_id = payload.get("simulation_id")
    if not isinstance(simulation_id, str) or not simulation_id:
        return {"ok": True, "ignored": True}
    speaker = payload.get("speaker") or "unknown"
    text = payload.get("text") or ""
    ts = payload.get("timestamp")
    now = datetime.now(timezone.utc)
    timestamp = now
    if ts:
        try:
            timestamp = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except Exception:
            timestamp = now

    # Determine turn_number
    turn_number = payload.get("turn_number")
    if not isinstance(turn_number, int):
        last = await db.transcripts.find_one(
            {"simulation_id": simulation_id}, sort=[("turn_number", -1)]
        )
        turn_number = int(last["turn_number"]) + 1 if last else 1

    await db.transcripts.insert_one(
        {
            "simulation_id": simulation_id,
            "turn_number": turn_number,
            "speaker": speaker,
            "text": text,
            "timestamp": timestamp,
            "sentiment": payload.get("sentiment"),
            "hinglish_detected": payload.get("hinglish_detected"),
            "keywords": payload.get("keywords") or [],
        }
    )

    seq = await _next_sequence(db, simulation_id)
    await db.events.insert_one(
        {
            "simulation_id": simulation_id,
            "event_type": "transcript",
            "timestamp": timestamp,
            "sequence_number": seq,
            "data": {
                "turn_number": turn_number,
                "speaker": speaker,
                "text": text[:240],
            },
        }
    )

    return {"ok": True}


@router.post("/bolna/execution")
async def bolna_execution_webhook(payload: dict) -> dict:
    """Bolna sends execution snapshots to this webhook.

    Per docs, payload matches GET /executions/{execution_id}.
    """

    db = get_db()
    _dump_bolna_payload(kind="execution", payload=payload)
    simulation_id = _extract_simulation_id_from_execution(payload)
    if not simulation_id:
        # Can't associate to a simulation; still acknowledge to avoid retries.
        return {"ok": True, "ignored": True}

    status = (payload.get("status") or "").lower()
    execution_id = payload.get("id")
    updated_at = _parse_dt(payload.get("updated_at") or payload.get("created_at"))

    # Store a raw snapshot event
    seq = await _next_sequence(db, simulation_id)
    await db.events.insert_one(
        {
            "simulation_id": simulation_id,
            "event_type": f"bolna_{status}" if status else "bolna_execution",
            "timestamp": updated_at,
            "sequence_number": seq,
            "data": {
                "execution_id": execution_id,
                "status": status,
                "telephony_data": payload.get("telephony_data"),
                "error_message": payload.get("error_message"),
            },
        }
    )

    # Update simulation status
    if status in ("queued", "ringing", "initiated"):
        await db.simulations.update_one(
            {"simulation_id": simulation_id},
            {"$set": {"status": "pending", "bolna_call_id": execution_id}},
        )
    elif status in ("in-progress",):
        await db.simulations.update_one(
            {"simulation_id": simulation_id},
            {
                "$set": {
                    "status": "running",
                    "started_at": updated_at,
                    "bolna_call_id": execution_id,
                }
            },
        )
    elif status in ("completed", "call-disconnected"):
        await db.simulations.update_one(
            {"simulation_id": simulation_id},
            {
                "$set": {
                    "status": "completed",
                    "completed_at": updated_at,
                    "bolna_call_id": execution_id,
                }
            },
        )
    elif status in ("no-answer", "busy", "failed", "error", "canceled", "balance-low"):
        await db.simulations.update_one(
            {"simulation_id": simulation_id},
            {
                "$set": {
                    "status": "failed",
                    "completed_at": updated_at,
                    "bolna_call_id": execution_id,
                    "outcome": {
                        "completed": False,
                        "error": payload.get("error_message") or status,
                    },
                }
            },
        )

    # If transcript present, store as a snapshot turn (best-effort)
    transcript = payload.get("transcript")
    if isinstance(transcript, str) and transcript.strip():
        last = await db.transcripts.find_one(
            {"simulation_id": simulation_id}, sort=[("turn_number", -1)]
        )
        turn_number = int(last["turn_number"]) + 1 if last else 1
        await db.transcripts.insert_one(
            {
                "simulation_id": simulation_id,
                "turn_number": turn_number,
                "speaker": "bolna",
                "text": transcript,
                "timestamp": updated_at,
            }
        )

    return {"ok": True}


@router.post("/frustration")
async def frustration_tool(payload: dict) -> dict:
    db = get_db()
    simulation_id = payload.get("simulation_id")
    if not isinstance(simulation_id, str) or not simulation_id:
        return {"ok": True, "ignored": True}
    now = datetime.now(timezone.utc)
    seq = await _next_sequence(db, simulation_id)
    await db.events.insert_one(
        {
            "simulation_id": simulation_id,
            "event_type": "frustration_expressed",
            "timestamp": now,
            "sequence_number": seq,
            "data": payload,
        }
    )
    return {"ok": True}


@router.post("/escalation")
async def escalation_tool(payload: dict) -> dict:
    db = get_db()
    simulation_id = payload.get("simulation_id")
    if not isinstance(simulation_id, str) or not simulation_id:
        return {"ok": True, "ignored": True}
    now = datetime.now(timezone.utc)
    seq = await _next_sequence(db, simulation_id)
    await db.events.insert_one(
        {
            "simulation_id": simulation_id,
            "event_type": "escalation_requested",
            "timestamp": now,
            "sequence_number": seq,
            "data": payload,
        }
    )
    return {"ok": True}


@router.post("/roi_question")
async def roi_tool(payload: dict) -> dict:
    db = get_db()
    simulation_id = payload.get("simulation_id")
    if not isinstance(simulation_id, str) or not simulation_id:
        return {"ok": True, "ignored": True}
    now = datetime.now(timezone.utc)
    seq = await _next_sequence(db, simulation_id)
    await db.events.insert_one(
        {
            "simulation_id": simulation_id,
            "event_type": "roi_question",
            "timestamp": now,
            "sequence_number": seq,
            "data": payload,
        }
    )
    return {"ok": True}
