"""Testing helper endpoints: 1-click deterministic Base State resets (BS-1..BS-6)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, Response, status

from backend.auth import clear_session_cookie, set_session_cookie
from backend.seed import BASE_STATE_DESCRIPTIONS, reset_to_base_state

router = APIRouter(prefix="/api/testing", tags=["Testing Utilities"])


@router.get("/state")
def get_testing_info() -> dict[str, Any]:
    return {
        "base_states": BASE_STATE_DESCRIPTIONS,
    }


@router.post("/reset")
def reset_state(
    response: Response,
    state: str = Query(default="BS-1", description="Base state ID: BS-1 through BS-6"),
) -> dict[str, Any]:
    try:
        info, session_token = reset_to_base_state(state)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    if session_token:
        set_session_cookie(response, session_token)
    else:
        clear_session_cookie(response)

    return info
