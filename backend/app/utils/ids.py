from __future__ import annotations

import secrets
from datetime import datetime, timezone


def new_simulation_id(prefix: str = "sim") -> str:
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    rnd = secrets.token_hex(3)
    return f"{prefix}_{ts}_{rnd}"
