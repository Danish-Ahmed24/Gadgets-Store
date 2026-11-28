"""Verification tests proving Build v1.0 seeded edge-case defects reproduce deterministically."""

from fastapi.testclient import TestClient

from tests.test_checkout import VALID_CHECKOUT


def test_bug01_v1_promo_rejects_lowercase_and_whitespace(client_v1_bugs: TestClient) -> None:
    client_v1_bugs.post("/api/testing/reset", params={"state": "BS-3"})

    # Exact uppercase works
    assert client_v1_bugs.post("/api/cart/promo", json={"code": "SAVE10"}).status_code == 200

    # Lowercase or padded whitespace fails in Build v1.0 (BUG-01)
    assert client_v1_bugs.post("/api/cart/promo", json={"code": "save10"}).status_code == 404
    assert client_v1_bugs.post("/api/cart/promo", json={"code": " SAVE10 "}).status_code == 404


def test_bug02_v1_cart_allows_cumulative_stock_bypass(client_v1_bugs: TestClient) -> None:
    # BS-4 already has 2x MagCharge Dock (stock=2) in cart
    client_v1_bugs.post("/api/testing/reset", params={"state": "BS-4"})

    # Adding 1 more succeeds in Build v1.0 because only incoming qty (1 <= 2) is checked!
    res = client_v1_bugs.post("/api/cart/items", json={"product_id": 7, "quantity": 1})
    assert res.status_code == 200
    item = res.json()["items"][0]
    assert item["quantity"] == 3
    assert item["stock"] == 2
    assert item["exceeds_stock"] is True


def test_bug03_v1_checkout_accepts_expired_card(client_v1_bugs: TestClient) -> None:
    client_v1_bugs.post("/api/testing/reset", params={"state": "BS-3"})

    # Past date 01/20 passes MM/YY regex and succeeds in Build v1.0 (BUG-03)
    res = client_v1_bugs.post("/api/orders", json={**VALID_CHECKOUT, "card_expiry": "01/20"})
    assert res.status_code == 201
    assert res.json()["status"] == "Confirmed"
