"""Authentication endpoints (FR-1 through FR-4)."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Cookie, HTTPException, Response, status

from backend.auth import (
    SESSION_COOKIE_NAME,
    clear_session_cookie,
    create_session,
    get_current_user_optional,
    hash_password,
    set_session_cookie,
    utc_now_iso,
    verify_password,
)
from backend.database import get_db
from backend.models import LoginRequest, SignupRequest

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest, response: Response) -> dict[str, Any]:
    now = utc_now_iso()
    password_hash = hash_password(payload.password)

    with get_db() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE email = ? COLLATE NOCASE", (payload.email,)
        ).fetchone()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered.",
            )

        conn.execute("BEGIN IMMEDIATE")
        try:
            cur = conn.execute(
                "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
                (payload.name, payload.email, password_hash, now),
            )
            user_id = int(cur.lastrowid)
            token = create_session(conn, user_id)
            conn.execute("COMMIT")
        except sqlite3.IntegrityError:
            conn.execute("ROLLBACK")
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered.",
            )
        except Exception:
            conn.execute("ROLLBACK")
            raise

    set_session_cookie(response, token)
    return {
        "authenticated": True,
        "user": {
            "id": user_id,
            "name": payload.name,
            "email": payload.email,
            "created_at": now,
        },
    }


@router.post("/login")
def login(payload: LoginRequest, response: Response) -> dict[str, Any]:
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, name, email, password_hash, created_at FROM users WHERE email = ? COLLATE NOCASE",
            (payload.email,),
        ).fetchone()

        if not row or not verify_password(payload.password, row["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        conn.execute("BEGIN IMMEDIATE")
        try:
            token = create_session(conn, row["id"])
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise

    set_session_cookie(response, token)
    return {
        "authenticated": True,
        "user": {
            "id": row["id"],
            "name": row["name"],
            "email": row["email"],
            "created_at": row["created_at"],
        },
    }


@router.post("/logout")
def logout(
    response: Response,
    gs_session: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME),
) -> dict[str, Any]:
    if gs_session:
        with get_db() as conn:
            conn.execute("DELETE FROM sessions WHERE token = ?", (gs_session,))
    clear_session_cookie(response)
    return {"ok": True, "authenticated": False}


@router.get("/me")
def me(
    gs_session: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME),
) -> dict[str, Any]:
    user = get_current_user_optional(gs_session)
    return {
        "authenticated": user is not None,
        "user": user,
    }
