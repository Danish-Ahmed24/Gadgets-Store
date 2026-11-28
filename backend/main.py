"""FastAPI application entry point for Gadgets Store."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.database import init_db
from backend.routers import (
    auth_routes,
    cart_routes,
    order_routes,
    product_routes,
    testing_routes,
)
from backend.seed import seed_if_empty

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    seed_if_empty()
    yield


app = FastAPI(
    title="Gadgets Store API",
    description="Local-first Mini E-Commerce Storefront selling tech gadgets.",
    version="1.1.0",
    lifespan=lifespan,
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
    field_errors: dict[str, str] = {}
    messages: list[str] = []
    safe_errors: list[dict[str, Any]] = []
    for err in exc.errors():
        loc = [str(part) for part in err.get("loc", []) if part not in ("body", "query", "path")]
        field_name = loc[-1] if loc else "form"
        raw_msg = err.get("msg", "Invalid value")
        clean_msg = raw_msg.removeprefix("Value error, ").strip()
        if field_name not in field_errors:
            field_errors[field_name] = clean_msg
        messages.append(clean_msg)
        safe_errors.append({"field": field_name, "message": clean_msg, "type": err.get("type", "")})

    return JSONResponse(
        status_code=422,
        content={
            "detail": messages[0] if messages else "Validation failed.",
            "field_errors": field_errors,
            "errors": safe_errors,
        },
    )


app.include_router(auth_routes.router)
app.include_router(product_routes.router)
app.include_router(cart_routes.router)
app.include_router(order_routes.router)
app.include_router(testing_routes.router)


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"status": "ok"}


if (FRONTEND_DIR / "js").exists():
    app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")
if (FRONTEND_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR / "assets")), name="assets")


@app.get("/styles.css")
def serve_styles() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "styles.css", media_type="text/css")


@app.get("/favicon.ico")
def serve_favicon_ico() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "assets" / "brand" / "favicon.ico", media_type="image/x-icon")


@app.get("/favicon.svg")
def serve_favicon_svg() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "assets" / "brand" / "favicon.svg", media_type="image/svg+xml")


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html", media_type="text/html")
