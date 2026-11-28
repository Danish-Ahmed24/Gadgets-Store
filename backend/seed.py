"""Database seeding and deterministic SQE Base State (BS-1..BS-6) builders."""

from __future__ import annotations

from typing import Any

from backend.auth import create_session, hash_password, utc_now_iso
from backend.database import get_db

SEED_USER = {
    "name": "Alex Tester",
    "email": "alex.tester@gadgets-store.test",
    "password": "Password123",
}

SEED_PROMOS = [
    {
        "code": "SAVE10",
        "discount_type": "percent",
        "discount_value": 10,
        "min_order_cents": 0,
        "expires_at": "2027-12-31",
        "is_active": 1,
        "description": "10% off your entire order",
    },
    {
        "code": "EXPIRED20",
        "discount_type": "percent",
        "discount_value": 20,
        "min_order_cents": 0,
        "expires_at": "2025-12-31",
        "is_active": 1,
        "description": "20% off holiday promotion (expired)",
    },
]

SEED_PRODUCTS = [
    {
        "id": 1,
        "sku": "GS-AUD-01",
        "name": "ProNoise ANC Headphones",
        "category": "Audio",
        "description": "Over-ear studio headphones with adaptive ANC, 40-hour battery, and anodized aluminum yokes.",
        "price_cents": 14999,
        "stock": 8,
        "image_url": "/assets/products/pronoise-anc-headphones.jpg",
    },
    {
        "id": 2,
        "sku": "GS-AUD-02",
        "name": "PulseBuds Mini Earbuds",
        "category": "Audio",
        "description": "Compact low-latency wireless earbuds with dual-beam microphones and pebble charging case.",
        "price_cents": 7950,
        "stock": 15,
        "image_url": "/assets/products/pulsebuds-mini-earbuds.jpg",
    },
    {
        "id": 3,
        "sku": "GS-WRB-01",
        "name": "ChronoFit OLED Smartwatch",
        "category": "Wearables",
        "description": "Sapphire-glass OLED smartwatch featuring GPS tracking, heart-rate sensor, and 7-day battery.",
        "price_cents": 22900,
        "stock": 5,
        "image_url": "/assets/products/chronofit-oled-smartwatch.jpg",
    },
    {
        "id": 4,
        "sku": "GS-WRB-02",
        "name": "PulseBand Fitness Tracker",
        "category": "Wearables",
        "description": "Featherweight waterproof band with continuous sleep metrics and crisp monochrome display.",
        "price_cents": 4999,
        "stock": 12,
        "image_url": "/assets/products/pulseband-fitness-tracker.jpg",
    },
    {
        "id": 5,
        "sku": "GS-PER-01",
        "name": "Quantum Mechanical Keyboard",
        "category": "Peripherals",
        "description": "75% CNC aluminum hot-swappable mechanical keyboard with tactile switches and PBT keycaps.",
        "price_cents": 12999,
        "stock": 0,
        "image_url": "/assets/products/quantum-mechanical-keyboard.jpg",
    },
    {
        "id": 6,
        "sku": "GS-PER-02",
        "name": "GlidePro Wireless Mouse",
        "category": "Peripherals",
        "description": "Precision 8000 DPI optical mouse with machined aluminum scroll wheel and tri-mode wireless.",
        "price_cents": 6499,
        "stock": 3,
        "image_url": "/assets/products/glidepro-wireless-mouse.jpg",
    },
    {
        "id": 7,
        "sku": "GS-ACC-01",
        "name": "MagCharge 3-in-1 Dock",
        "category": "Accessories",
        "description": "Weighted aluminum magnetic charging stand delivering 15W fast charge for phone, watch, and buds.",
        "price_cents": 5999,
        "stock": 2,
        "image_url": "/assets/products/magcharge-3in1-dock.jpg",
    },
    {
        "id": 8,
        "sku": "GS-ACC-02",
        "name": "HyperLink USB-C 7-in-1 Hub",
        "category": "Accessories",
        "description": "Brushed aluminum USB-C dock with 4K HDMI, 100W PD passthrough, SD reader, and 10Gbps ports.",
        "price_cents": 3499,
        "stock": 20,
        "image_url": "/assets/products/hyperlink-usbc-hub.jpg",
    },
    {
        "id": 9,
        "sku": "GS-SMH-01",
        "name": "NanoDash 4K Action Cam",
        "category": "Smart Home",
        "description": "Pocket-sized stabilized 4K60 waterproof camera with wide-angle glass optics and magnetic mount.",
        "price_cents": 29999,
        "stock": 1,
        "image_url": "/assets/products/nanodash-4k-action-cam.jpg",
    },
    {
        "id": 10,
        "sku": "GS-SMH-02",
        "name": "LumiGlow RGB Smart Bulb",
        "category": "Smart Home",
        "description": "Matter-compatible frosted smart LED bulb with tunable warm white and 16M RGB spectrum.",
        "price_cents": 1999,
        "stock": 25,
        "image_url": "/assets/products/lumiglow-rgb-smart-bulb.jpg",
    },
]

BASE_STATE_DESCRIPTIONS = {
    "BS-1": "Logged-Out Guest: Fresh seeded catalog (10 products), no active session.",
    "BS-2": "Logged-In Empty Cart: Authenticated as Alex Tester, 0 cart items, no promo.",
    "BS-3": "Logged-In Cart (1 Item): 1x ProNoise ANC Headphones ($149.99), no promo.",
    "BS-4": "Logged-In Max-Stock Cart + Promo: 2x MagCharge 3-in-1 Dock (stock 2) with SAVE10 active.",
    "BS-5": "Out-of-Stock & Low-Stock Focus: Logged in with empty cart; Keyboard stock=0, Action Cam stock=1.",
    "BS-6": "Post-Checkout Completed Order: 1 confirmed order (GS-2026-0001), empty cart, Headphones stock=7.",
}


def _insert_baseline_data(conn: Any) -> int:
    now = utc_now_iso()
    cur = conn.execute(
        "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
        (
            SEED_USER["name"],
            SEED_USER["email"].lower(),
            hash_password(SEED_USER["password"]),
            now,
        ),
    )
    user_id = int(cur.lastrowid)

    for p in SEED_PRODUCTS:
        conn.execute(
            """
            INSERT INTO products (id, sku, name, category, description, price_cents, stock, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                p["id"],
                p["sku"],
                p["name"],
                p["category"],
                p["description"],
                p["price_cents"],
                p["stock"],
                p["image_url"],
            ),
        )

    for promo in SEED_PROMOS:
        conn.execute(
            """
            INSERT INTO promo_codes (code, discount_type, discount_value, min_order_cents, expires_at, is_active, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                promo["code"],
                promo["discount_type"],
                promo["discount_value"],
                promo["min_order_cents"],
                promo["expires_at"],
                promo["is_active"],
                promo["description"],
            ),
        )
    return user_id


def seed_if_empty() -> None:
    with get_db() as conn:
        count = conn.execute("SELECT COUNT(*) AS c FROM products").fetchone()["c"]
        if count == 0:
            conn.execute("BEGIN IMMEDIATE")
            try:
                _insert_baseline_data(conn)
                conn.execute("COMMIT")
            except Exception:
                conn.execute("ROLLBACK")
                raise


def reset_to_base_state(state_id: str) -> tuple[dict[str, Any], str | None]:
    normalized = state_id.strip().upper()
    if normalized not in BASE_STATE_DESCRIPTIONS:
        raise ValueError(f"Unknown base state '{state_id}'. Valid states: {', '.join(BASE_STATE_DESCRIPTIONS)}")

    now = utc_now_iso()
    with get_db() as conn:
        conn.execute("BEGIN IMMEDIATE")
        try:
            for table in (
                "order_items",
                "orders",
                "user_active_promos",
                "cart_items",
                "sessions",
                "promo_codes",
                "products",
                "users",
            ):
                conn.execute(f"DELETE FROM {table}")
            conn.execute("DELETE FROM sqlite_sequence")

            user_id = _insert_baseline_data(conn)
            session_token: str | None = None

            if normalized in ("BS-2", "BS-3", "BS-4", "BS-5", "BS-6"):
                session_token = create_session(conn, user_id)

            if normalized == "BS-3":
                conn.execute(
                    "INSERT INTO cart_items (user_id, product_id, quantity, updated_at) VALUES (?, ?, ?, ?)",
                    (user_id, 1, 1, now),
                )
            elif normalized == "BS-4":
                conn.execute(
                    "INSERT INTO cart_items (user_id, product_id, quantity, updated_at) VALUES (?, ?, ?, ?)",
                    (user_id, 7, 2, now),
                )
                conn.execute(
                    "INSERT INTO user_active_promos (user_id, promo_code, applied_at) VALUES (?, ?, ?)",
                    (user_id, "SAVE10", now),
                )
            elif normalized == "BS-6":
                # 1 completed order for 1x ProNoise ANC Headphones, stock 8 -> 7
                conn.execute("UPDATE products SET stock = stock - 1 WHERE id = 1")
                cur = conn.execute(
                    """
                    INSERT INTO orders (
                        order_number, user_id, full_name, shipping_address, city,
                        postal_code, phone, card_last4, promo_code,
                        subtotal_cents, discount_cents, total_cents, status, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        "GS-2026-0001",
                        user_id,
                        "Alex Tester",
                        "420 Circuit Ave, Suite 4B",
                        "Austin",
                        "78701",
                        "5125550199",
                        "4242",
                        None,
                        14999,
                        0,
                        14999,
                        "Confirmed",
                        now,
                    ),
                )
                order_id = int(cur.lastrowid)
                conn.execute(
                    """
                    INSERT INTO order_items (
                        order_id, product_id, product_name, unit_price_cents, quantity, line_total_cents
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (order_id, 1, "ProNoise ANC Headphones", 14999, 1, 14999),
                )

            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise

    return (
        {
            "state": normalized,
            "description": BASE_STATE_DESCRIPTIONS[normalized],
            "authenticated": session_token is not None,
            "user_email": SEED_USER["email"] if session_token else None,
        },
        session_token,
    )
