"""Automated tests for Module 5: Checkout, Stock Deduction & Order History (FR-16..FR-19)."""

from fastapi.testclient import TestClient

VALID_CHECKOUT = {
    "full_name": "Alex Tester",
    "shipping_address": "420 Circuit Ave, Suite 4B",
    "city": "Austin",
    "postal_code": "78701",
    "phone": "512-555-0199",
    "card_number": "4242 4242 4242 4242",
    "card_expiry": "12/28",
    "card_cvv": "123",
}


def test_fr16_checkout_validation_rules(client: TestClient) -> None:
    client.post("/api/testing/reset", params={"state": "BS-3"})

    # Short phone (9 digits)
    r_phone = client.post("/api/orders", json={**VALID_CHECKOUT, "phone": "123456789"})
    assert r_phone.status_code == 422
    assert "phone" in r_phone.json()["field_errors"]

    # 15-digit card
    r_card = client.post("/api/orders", json={**VALID_CHECKOUT, "card_number": "424242424242424"})
    assert r_card.status_code == 422
    assert "card_number" in r_card.json()["field_errors"]

    # Expired card rejected when BUG-03 is False
    r_exp = client.post("/api/orders", json={**VALID_CHECKOUT, "card_expiry": "01/20"})
    assert r_exp.status_code == 422
    assert "card_expiry" in r_exp.json()["field_errors"]

    # Bad CVV (2 digits)
    r_cvv = client.post("/api/orders", json={**VALID_CHECKOUT, "card_cvv": "12"})
    assert r_cvv.status_code == 422

    # Ensure stock was NOT deducted on failed validations
    prod = client.get("/api/products/1").json()
    assert prod["stock"] == 8


def test_fr17_fr18_fr19_atomic_checkout_stock_deduction_and_history(client: TestClient) -> None:
    # Start at BS-4: 2x MagCharge Dock (stock=2) + SAVE10
    client.post("/api/testing/reset", params={"state": "BS-4"})

    res = client.post("/api/orders", json=VALID_CHECKOUT)
    assert res.status_code == 201
    order = res.json()
    assert order["order_number"].startswith("GS-")
    assert order["payment"]["card_last4"] == "4242"
    assert order["promo_code"] == "SAVE10"
    assert order["subtotal_cents"] == 11998
    assert order["discount_cents"] == 1200
    assert order["total_cents"] == 10798

    # Cart & promo cleared
    cart = client.get("/api/cart").json()
    assert cart["item_count"] == 0
    assert cart["promo"] is None

    # Product stock reduced from 2 -> 0 (out_of_stock)
    dock = client.get("/api/products/7").json()
    assert dock["stock"] == 0
    assert dock["stock_status"] == "out_of_stock"

    # Order appears in history
    hist = client.get("/api/orders").json()
    assert hist["total"] == 1
    assert hist["orders"][0]["order_number"] == order["order_number"]


def test_all_six_base_states_reset_deterministically(client: TestClient) -> None:
    for bs in ("BS-1", "BS-2", "BS-3", "BS-4", "BS-5", "BS-6"):
        r = client.post("/api/testing/reset", params={"state": bs})
        assert r.status_code == 200
        assert r.json()["state"] == bs

    # Verify BS-6 post-order state specifically
    assert client.get("/api/orders").json()["total"] == 1
    assert client.get("/api/products/1").json()["stock"] == 7
    assert client.get("/api/cart").json()["item_count"] == 0
