"""Checkout, atomic stock deduction, and order history endpoints (FR-16..FR-19)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from backend.auth import require_current_user, utc_now_iso
from backend.database import get_db
from backend.models import CheckoutRequest, cents_to_dollars, format_currency
from backend.routers.cart_routes import build_cart_response

router = APIRouter(prefix="/api/orders", tags=["Orders & Checkout"])


def serialize_order(conn: Any, order_row: Any) -> dict[str, Any]:
    item_rows = conn.execute(
        """
        SELECT product_id, product_name, unit_price_cents, quantity, line_total_cents
        FROM order_items
        WHERE order_id = ?
        ORDER BY id ASC
        """,
        (order_row["id"],),
    ).fetchall()

    items = [
        {
            "product_id": int(r["product_id"]),
            "product_name": r["product_name"],
            "unit_price_cents": int(r["unit_price_cents"]),
            "unit_price": cents_to_dollars(int(r["unit_price_cents"])),
            "unit_price_formatted": format_currency(int(r["unit_price_cents"])),
            "quantity": int(r["quantity"]),
            "line_total_cents": int(r["line_total_cents"]),
            "line_total": cents_to_dollars(int(r["line_total_cents"])),
            "line_total_formatted": format_currency(int(r["line_total_cents"])),
        }
        for r in item_rows
    ]

    sub = int(order_row["subtotal_cents"])
    disc = int(order_row["discount_cents"])
    tot = int(order_row["total_cents"])

    return {
        "id": int(order_row["id"]),
        "order_number": order_row["order_number"],
        "status": order_row["status"],
        "created_at": order_row["created_at"],
        "shipping": {
            "full_name": order_row["full_name"],
            "shipping_address": order_row["shipping_address"],
            "city": order_row["city"],
            "postal_code": order_row["postal_code"],
            "phone": order_row["phone"],
        },
        "payment": {
            "card_last4": order_row["card_last4"],
            "card_masked": f"•••• •••• •••• {order_row['card_last4']}",
        },
        "promo_code": order_row["promo_code"],
        "subtotal_cents": sub,
        "subtotal": cents_to_dollars(sub),
        "subtotal_formatted": format_currency(sub),
        "discount_cents": disc,
        "discount": cents_to_dollars(disc),
        "discount_formatted": format_currency(disc),
        "total_cents": tot,
        "total": cents_to_dollars(tot),
        "total_formatted": format_currency(tot),
        "items": items,
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_order(
    payload: CheckoutRequest,
    user: dict[str, Any] = Depends(require_current_user),
) -> dict[str, Any]:
    now = utc_now_iso()
    year = datetime.now(timezone.utc).year

    with get_db() as conn:
        conn.execute("BEGIN IMMEDIATE")
        try:
            cart = build_cart_response(conn, user["id"])
            if not cart["items"]:
                conn.execute("ROLLBACK")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot checkout with an empty cart.",
                )

            # FR-17: Re-verify stock atomically for every cart item before deducting
            for item in cart["items"]:
                prod = conn.execute(
                    "SELECT stock, name FROM products WHERE id = ?",
                    (item["product_id"],),
                ).fetchone()
                if not prod or int(prod["stock"]) < int(item["quantity"]):
                    avail = int(prod["stock"]) if prod else 0
                    conn.execute("ROLLBACK")
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Insufficient stock for {item['name']} (only {avail} left, cart has {item['quantity']}).",
                    )

            # Deduct stock
            for item in cart["items"]:
                conn.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ?",
                    (item["quantity"], item["product_id"]),
                )

            # Generate deterministic unique order number
            max_id_row = conn.execute("SELECT COALESCE(MAX(id), 0) AS m FROM orders").fetchone()
            next_seq = int(max_id_row["m"]) + 1
            order_number = f"GS-{year}-{next_seq:04d}"

            promo_code = cart["promo"]["code"] if cart["promo"] else None
            card_last4 = payload.card_number[-4:]

            cur = conn.execute(
                """
                INSERT INTO orders (
                    order_number, user_id, full_name, shipping_address, city,
                    postal_code, phone, card_last4, promo_code,
                    subtotal_cents, discount_cents, total_cents, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_number,
                    user["id"],
                    payload.full_name,
                    payload.shipping_address,
                    payload.city,
                    payload.postal_code,
                    payload.phone,
                    card_last4,
                    promo_code,
                    cart["subtotal_cents"],
                    cart["discount_cents"],
                    cart["total_cents"],
                    "Confirmed",
                    now,
                ),
            )
            order_id = int(cur.lastrowid)

            for item in cart["items"]:
                conn.execute(
                    """
                    INSERT INTO order_items (
                        order_id, product_id, product_name, unit_price_cents, quantity, line_total_cents
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        order_id,
                        item["product_id"],
                        item["name"],
                        item["unit_price_cents"],
                        item["quantity"],
                        item["line_total_cents"],
                    ),
                )

            # Clear cart and applied promo
            conn.execute("DELETE FROM cart_items WHERE user_id = ?", (user["id"],))
            conn.execute("DELETE FROM user_active_promos WHERE user_id = ?", (user["id"],))

            order_row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            result = serialize_order(conn, order_row)
            conn.execute("COMMIT")
            return result
        except HTTPException:
            raise
        except Exception:
            conn.execute("ROLLBACK")
            raise


@router.get("")
def list_orders(user: dict[str, Any] = Depends(require_current_user)) -> dict[str, Any]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC",
            (user["id"],),
        ).fetchall()
        orders = [serialize_order(conn, r) for r in rows]
    return {"orders": orders, "total": len(orders)}


@router.get("/{order_number}")
def get_order(
    order_number: str,
    user: dict[str, Any] = Depends(require_current_user),
) -> dict[str, Any]:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM orders WHERE order_number = ? AND user_id = ?",
            (order_number, user["id"]),
        ).fetchone()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found.",
            )
        return serialize_order(conn, row)
