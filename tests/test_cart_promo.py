"""Automated tests for Modules 3 & 4: Shopping Cart & Promo Engine (FR-9 through FR-15)."""

from fastapi.testclient import TestClient


def test_fr9_fr10_fr11_cart_boundaries_and_operations(client: TestClient) -> None:
    # Start at BS-2 (logged-in empty cart)
    reset = client.post("/api/testing/reset", params={"state": "BS-2"})
    assert reset.status_code == 200

    # Reject 0 and negative quantities
    assert client.post("/api/cart/items", json={"product_id": 1, "quantity": 0}).status_code == 400
    assert client.post("/api/cart/items", json={"product_id": 1, "quantity": -2}).status_code == 400

    # Reject out-of-stock product (id=5, stock=0)
    oos = client.post("/api/cart/items", json={"product_id": 5, "quantity": 1})
    assert oos.status_code == 400

    # Add 2 of MagCharge Dock (id=7, stock=2)
    add_ok = client.post("/api/cart/items", json={"product_id": 7, "quantity": 2})
    assert add_ok.status_code == 200
    assert add_ok.json()["subtotal_cents"] == 11998

    # Cumulative add exceeding stock is blocked (FR-9 compliant when BUG-02 is False)
    add_over = client.post("/api/cart/items", json={"product_id": 7, "quantity": 1})
    assert add_over.status_code == 400

    # Update quantity rejects 0, negative, and over stock
    assert client.patch("/api/cart/items/7", json={"quantity": 0}).status_code == 400
    assert client.patch("/api/cart/items/7", json={"quantity": 3}).status_code == 400

    # Valid update to 1
    upd = client.patch("/api/cart/items/7", json={"quantity": 1})
    assert upd.status_code == 200
    assert upd.json()["subtotal_cents"] == 5999

    # Remove item
    rem = client.delete("/api/cart/items/7")
    assert rem.status_code == 200
    assert rem.json()["item_count"] == 0


def test_fr13_fr14_fr15_promo_engine_and_recalculation(client: TestClient) -> None:
    # Empty cart rejects promo
    client.post("/api/testing/reset", params={"state": "BS-2"})
    assert client.post("/api/cart/promo", json={"code": "SAVE10"}).status_code == 400

    # BS-3: 1x Headphones ($149.99)
    client.post("/api/testing/reset", params={"state": "BS-3"})

    # Expired promo rejected
    exp = client.post("/api/cart/promo", json={"code": "EXPIRED20"})
    assert exp.status_code == 400
    assert "expired" in exp.json()["detail"].lower()

    # Unknown promo rejected
    unk = client.post("/api/cart/promo", json={"code": "FAKE99"})
    assert unk.status_code == 404

    # Valid promo with whitespace & lowercase normalized (FR-14 compliant when BUG-01 is False)
    applied = client.post("/api/cart/promo", json={"code": " save10 "})
    assert applied.status_code == 200
    data = applied.json()
    assert data["promo"]["code"] == "SAVE10"
    assert data["subtotal_cents"] == 14999
    assert data["discount_cents"] == 1500  # 10% of 14999 rounded half-up = 1500
    assert data["total_cents"] == 13499

    # Updating quantity recalculates discount automatically (FR-15)
    upd = client.patch("/api/cart/items/1", json={"quantity": 2}).json()
    assert upd["subtotal_cents"] == 29998
    assert upd["discount_cents"] == 3000
    assert upd["total_cents"] == 26998

    # Removing last item clears promo automatically (FR-15)
    after_del = client.delete("/api/cart/items/1").json()
    assert after_del["item_count"] == 0
    assert after_del["promo"] is None
    assert after_del["discount_cents"] == 0
