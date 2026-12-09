"""GET /api/llm/health and /api/llm/usage. Read-only; no secrets, no prompts."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from pulse.llm.router import get_llm_router

llm_router = APIRouter(prefix="/api/llm", tags=["llm"])


@llm_router.get("/health")
async def llm_health() -> dict[str, Any]:
    from pulse.config import get_settings

    r = get_llm_router()
    return {**r.health(), "model": get_settings().llm_model}


@llm_router.get("/usage")
async def llm_usage() -> dict[str, Any]:
    return get_llm_router().usage.summary()
