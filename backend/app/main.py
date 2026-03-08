from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import close_db
from app.routers.simulations import router as simulations_router
from app.routers.webhooks import router as webhooks_router


app = FastAPI(title="PersonaPilot API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        o.strip() for o in settings.cors_allow_origins.split(",") if o.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
    return {"ok": True}


app.include_router(simulations_router)
app.include_router(webhooks_router)


@app.on_event("shutdown")
async def _shutdown() -> None:
    await close_db()
