"""SQE Testing helper endpoints: 1-click Base State resets (BS-1..BS-6) and bug flag toggles."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, Response, status

from backend import bugs_config
from backend.auth import clear_session_cookie, set_session_cookie
from backend.models import BugFlagsUpdateRequest
from backend.seed import BASE_STATE_DESCRIPTIONS, reset_to_base_state

router = APIRouter(prefix="/api/testing", tags=["SQE Testing Utilities"])


@router.get("/state")
def get_testing_info() -> dict[str, Any]:
    return {
        "base_states": BASE_STATE_DESCRIPTIONS,
        "bug_flags": bugs_config.get_bug_flags(),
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

    return {
        **info,
        "bug_flags": bugs_config.get_bug_flags(),
    }


@router.patch("/bugs")
def update_bug_flags(payload: BugFlagsUpdateRequest) -> dict[str, Any]:
    updated = bugs_config.set_bug_flags(
        bug_01=payload.bug_01,
        bug_02=payload.bug_02,
        bug_03=payload.bug_03,
    )
    return {"bug_flags": updated}
