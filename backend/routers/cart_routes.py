"""Shopping cart and promo code endpoints (FR-9 through FR-15)."""

from __future__ import annotations

from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from backend import bugs_config
from backend.auth import require_current_user, utc_now_iso
from backend.database import get_db
from backend.models import (
    CartItemAddRequest,
    CartItemUpdateRequest,
    PromoApplyRequest,
    cents_to_dollars,
    format_currency,
)

router = APIRouter(prefix="/api/cart", tags=["Cart & Promo"])


def compute_discount_cents(subtotal_cents: int, promo_row: Any) -> int:
    if subtotal_cents <= 0 or promo_row is None:
        return 0
    if promo_row["discount_type"] == "percent":
        # Exact ROUND_HALF_UP in integer cents
        return (subtotal_cents * int(promo_row["discount_value"]) + 50) // 100
    return min(subtotal_cents, int(promo_row["discount_value"]))


def build_cart_response(conn: Any, user_id: int) -> dict[str, Any]:
    rows = conn.execute(
        """
        SELECT
            c.product_id,
            c.quantity,
            p.sku,
            p.name,
            p.category,
            p.price_cents,
            p.stock,
            p.image_url
        FROM cart_items c
        JOIN products p ON p.id = c.product_id
        WHERE c.user_id = ?
        ORDER BY c.id ASC
        """,
        (user_id,),
    ).fetchall()

    items: list[dict[str, Any]] = []
    subtotal_cents = 0
    item_count = 0

    for row in rows:
        qty = int(row["quantity"])
        unit_cents = int(row["price_cents"])
        line_cents = unit_cents * qty
        subtotal_cents += line_cents
        item_count += qty
        items.append(
            {
                "product_id": int(row["product_id"]),
                "sku": row["sku"],
                "name": row["name"],
                "category": row["category"],
                "unit_price_cents": unit_cents,
                "unit_price": cents_to_dollars(unit_cents),
                "unit_price_formatted": format_currency(unit_cents),
                "quantity": qty,
                "stock": int(row["stock"]),
                "exceeds_stock": qty > int(row["stock"]),
                "line_total_cents": line_cents,
                "line_total": cents_to_dollars(line_cents),
                "line_total_formatted": format_currency(line_cents),
                "image_url": row["image_url"],
            }
        )

    promo_row = conn.execute(
        """
        SELECT p.*
        FROM user_active_promos uap
        JOIN promo_codes p ON p.code = uap.promo_code
        WHERE uap.user_id = ?
        """,
        (user_id,),
    ).fetchone()

    active_promo: dict[str, Any] | None = None
    discount_cents = 0

    if promo_row is not None:
        today_iso = date.today().isoformat()
        still_valid = (
            len(items) > 0
            and int(promo_row["is_active"]) == 1
            and promo_row["expires_at"] >= today_iso
            and subtotal_cents >= int(promo_row["min_order_cents"])
        )
        if not still_valid:
            # FR-15: Auto-clear promo when cart becomes empty or no longer eligible
            conn.execute("DELETE FROM user_active_promos WHERE user_id = ?", (user_id,))
        else:
            discount_cents = compute_discount_cents(subtotal_cents, promo_row)
            active_promo = {
                "code": promo_row["code"],
                "discount_type": promo_row["discount_type"],
                "discount_value": int(promo_row["discount_value"]),
                "description": promo_row["description"],
                "expires_at": promo_row["expires_at"],
            }

    total_cents = max(0, subtotal_cents - discount_cents)

    return {
        "items": items,
        "item_count": item_count,
        "subtotal_cents": subtotal_cents,
        "subtotal": cents_to_dollars(subtotal_cents),
        "subtotal_formatted": format_currency(subtotal_cents),
        "discount_cents": discount_cents,
        "discount": cents_to_dollars(discount_cents),
        "discount_formatted": format_currency(discount_cents),
        "total_cents": total_cents,
        "total": cents_to_dollars(total_cents),
        "total_formatted": format_currency(total_cents),
        "promo": active_promo,
    }


@router.get("")
def get_cart(user: dict[str, Any] = Depends(require_current_user)) -> dict[str, Any]:
    with get_db() as conn:
        return build_cart_response(conn, user["id"])


@router.post("/items")
def add_cart_item(
    payload: CartItemAddRequest,
    user: dict[str, Any] = Depends(require_current_user),
) -> dict[str, Any]:
    if payload.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Quantity must be at least 1.",
        )

    now = utc_now_iso()
    with get_db() as conn:
        product = conn.execute(
            "SELECT id, name, stock FROM products WHERE id = ?", (payload.product_id,)
        ).fetchone()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found.",
            )

        available_stock = int(product["stock"])
        if available_stock <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product is out of stock.",
            )

        existing = conn.execute(
            "SELECT quantity FROM cart_items WHERE user_id = ? AND product_id = ?",
            (user["id"], payload.product_id),
        ).fetchone()
        existing_qty = int(existing["quantity"]) if existing else 0
        new_qty = existing_qty + payload.quantity

        # BUG-02 (FR-9): When enabled, validates incoming quantity <= stock only,
        # ignoring existing cart quantity and allowing cumulative stock bypass.
        if bugs_config.BUG_CART_ADD_IGNORES_EXISTING_QTY_STOCK:
            if payload.quantity > available_stock:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Requested quantity exceeds available stock ({available_stock} available).",
                )
        else:
            if new_qty > available_stock:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Requested quantity exceeds available stock ({available_stock} available; {existing_qty} already in cart).",
                )

        if existing:
            conn.execute(
                "UPDATE cart_items SET quantity = ?, updated_at = ? WHERE user_id = ? AND product_id = ?",
                (new_qty, now, user["id"], payload.product_id),
            )
        else:
            conn.execute(
                "INSERT INTO cart_items (user_id, product_id, quantity, updated_at) VALUES (?, ?, ?, ?)",
                (user["id"], payload.product_id, new_qty, now),
            )

        return build_cart_response(conn, user["id"])


@router.patch("/items/{product_id}")
def update_cart_item(
    product_id: int,
    payload: CartItemUpdateRequest,
    user: dict[str, Any] = Depends(require_current_user),
) -> dict[str, Any]:
    if payload.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Quantity must be at least 1. Use remove to delete an item.",
        )

    now = utc_now_iso()
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id FROM cart_items WHERE user_id = ? AND product_id = ?",
            (user["id"], product_id),
        ).fetchone()
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found in cart.",
            )

        product = conn.execute(
            "SELECT stock FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        available_stock = int(product["stock"])
        if payload.quantity > available_stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Requested quantity exceeds available stock ({available_stock} available).",
            )

        conn.execute(
            "UPDATE cart_items SET quantity = ?, updated_at = ? WHERE user_id = ? AND product_id = ?",
            (payload.quantity, now, user["id"], product_id),
        )
        return build_cart_response(conn, user["id"])


@router.delete("/items/{product_id}")
def remove_cart_item(
    product_id: int,
    user: dict[str, Any] = Depends(require_current_user),
) -> dict[str, Any]:
    with get_db() as conn:
        cur = conn.execute(
            "DELETE FROM cart_items WHERE user_id = ? AND product_id = ?",
            (user["id"], product_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found in cart.",
            )
        return build_cart_response(conn, user["id"])


@router.delete("")
def clear_cart(user: dict[str, Any] = Depends(require_current_user)) -> dict[str, Any]:
    with get_db() as conn:
        conn.execute("DELETE FROM cart_items WHERE user_id = ?", (user["id"],))
        conn.execute("DELETE FROM user_active_promos WHERE user_id = ?", (user["id"],))
        return build_cart_response(conn, user["id"])


@router.post("/promo")
def apply_promo(
    payload: PromoApplyRequest,
    user: dict[str, Any] = Depends(require_current_user),
) -> dict[str, Any]:
    if not payload.code or not payload.code.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please enter a promo code.",
        )

    with get_db() as conn:
        current_cart = build_cart_response(conn, user["id"])
        if not current_cart["items"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot apply promo code to an empty cart.",
            )

        # BUG-01 (FR-14): When enabled, skips .strip().upper() normalization on promo code lookup.
        lookup_code = (
            payload.code
            if bugs_config.BUG_PROMO_NO_TRIM_OR_CASE_NORMALIZATION
            else payload.code.strip().upper()
        )

        promo = conn.execute(
            "SELECT * FROM promo_codes WHERE code = ?", (lookup_code,)
        ).fetchone()

        if not promo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promo code not found.",
            )

        if int(promo["is_active"]) != 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Promo code is no longer active.",
            )

        if promo["expires_at"] < date.today().isoformat():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Promo code has expired.",
            )

        min_order = int(promo["min_order_cents"])
        if current_cart["subtotal_cents"] < min_order:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Minimum order amount of {format_currency(min_order)} required.",
            )

        now = utc_now_iso()
        conn.execute(
            """
            INSERT INTO user_active_promos (user_id, promo_code, applied_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET promo_code = excluded.promo_code, applied_at = excluded.applied_at
            """,
            (user["id"], promo["code"], now),
        )
        return build_cart_response(conn, user["id"])


@router.delete("/promo")
def remove_promo(user: dict[str, Any] = Depends(require_current_user)) -> dict[str, Any]:
    with get_db() as conn:
        conn.execute("DELETE FROM user_active_promos WHERE user_id = ?", (user["id"],))
        return build_cart_response(conn, user["id"])
