# PersonaPilot

PersonaPilot is a roleplay/simulation tool where multiple persona agents can be configured in Bolna and used by sales teams for call-based practice.

Because inbound calling was not available in the Bolna trial account at the time of building this, the system initiates simulations via outbound calls (Bolna calls the target phone number). The goal is to let sales people run realistic conversations against persona behaviors (tone, objections, impatience, ROI focus, etc.), while reliably capturing transcripts and events so sessions can be reviewed for coaching, training, and script testing.


## What This Project Does

- Creates a "simulation" representing one call run with a chosen persona and scenario.
- Initiates an outbound call via Bolna .
- Receives Bolna webhook updates (execution snapshots and optional transcript chunks).
- Stores all events and transcripts in MongoDB.
- Shows a web UI to create simulations, monitor a live transcript/event log, and view a report.

## Architecture

High-level flow:

1) Frontend (Next.js) creates a simulation via the backend API.
2) Backend (FastAPI) writes a `simulations` document in MongoDB and starts a Bolna outbound call.
3) Bolna sends webhooks back to the backend (execution snapshots, and optionally transcript updates).
4) Backend stores webhook payloads as events/transcript rows and updates simulation status.
5) Frontend polls the backend every ~2s to render live status, events, and transcript.
6) Frontend report view calls the backend report endpoint which computes insights/friction markers.

Components:

- `frontend/`: Next.js (Pages Router) UI
- `backend/`: FastAPI API + MongoDB persistence + Bolna webhook handlers
- MongoDB: stores simulations, events, transcripts, derived friction points
- Bolna: outbound telephony + agent execution + webhooks

## Backend (FastAPI)

Location: `backend/`

Key responsibilities:

- REST API for the UI
- Persist simulations/events/transcripts into MongoDB
- Bolna integration (start outbound call, handle webhook callbacks)
- Compute basic analytics (frustration score + friction points) from event/transcript stream

Important files:

- `backend/app/main.py`: FastAPI app + CORS + router wiring
- `backend/app/routers/simulations.py`: simulation CRUD + report endpoint
- `backend/app/routers/webhooks.py`: Bolna + tool webhook endpoints
- `backend/app/services/bolna_client.py`: Bolna outbound call wrapper
- `backend/app/database.py`: Mongo connection (Motor)

MongoDB collections:

- `simulations`: one document per run
- `events`: ordered event stream per simulation (webhooks, call lifecycle, derived markers)
- `transcripts`: per-turn transcript entries
- `friction_points`: derived friction markers from transcripts

Bolna webhook storage:

- `/webhook/bolna/execution` stores a snapshot event (example: `bolna_completed`) and updates the simulation status.
- `/webhook/bolna/transcript` stores transcript turns (if you configure Bolna to send them).

Note: For debugging payload shapes, the backend currently dumps raw Bolna webhook JSON into `backend/app/routers/bolna_webhook_*.json`.

## Frontend (Next.js)

Location: `frontend/`

Key responsibilities:

- Dashboard showing recent simulations
- Create simulation form (target phone/URL + scenario)
- Live monitor page (polling): status badge, event log, live transcript, frustration meter
- Report page: executive summary + timeline + insights + transcript review

The UI uses simple polling (no websockets) so it stays easy to run locally.

## Configuration

Backend environment variables (see `backend/README.md` for details):

- `MONGODB_URI` (required)
- `MONGODB_DB` (optional; default `personapilot`)

Bolna (optional):

- `BOLNA_API_KEY`
- `BOLNA_AGENT_ID`
- `BOLNA_WEBHOOK_URL`
- `BOLNA_FROM_PHONE_NUMBER` (optional)

Frontend:

- `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`)

Security note:

- Do not commit secrets. Keep keys/URIs only in local `.env` files. The repo includes `.gitignore` rules to ignore `.env`, `.venv`, `.next`, `node_modules`, etc.

## Running Locally

Backend:

```bash
cd backend

# create venv + install deps
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# set env vars (or use backend/.env)
export MONGODB_URI='mongodb://localhost:27017'
export MONGODB_DB='personapilot'

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Frontend:

```bash
cd frontend
npm install
export NEXT_PUBLIC_API_URL='http://localhost:8000'
npm run dev
```

## Extending To Multiple Personas

The intended direction is to support multiple personas (each with:
persona name/id, system prompt, voice, scenario behaviors, and webhook tooling).

In practice, you would:

- Maintain a persona registry (persona_id -> prompt/voice/settings)
- Let the UI pick persona_id during simulation creation
- Pass simulation_id + persona_id to Bolna as metadata
- Store everything under your own `simulation_id` so transcripts/events stay consistent and reviewable
