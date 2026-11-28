"""Automated tests for Module 2: Catalog, Search & Filters (FR-5 through FR-8)."""

from fastapi.testclient import TestClient


def test_fr5_catalog_listing_and_stock_badges(client: TestClient) -> None:
    res = client.get("/api/products")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 10

    by_id = {p["id"]: p for p in data["products"]}
    assert by_id[5]["stock"] == 0
    assert by_id[5]["stock_status"] == "out_of_stock"
    assert by_id[9]["stock"] == 1
    assert by_id[9]["stock_status"] == "low_stock"
    assert by_id[1]["stock"] == 8
    assert by_id[1]["stock_status"] == "in_stock"


def test_fr6_search_case_insensitive_and_case_sensitive(client: TestClient) -> None:
    # Default case-insensitive matches 'ANC'
    insensitive = client.get("/api/products", params={"q": "anc", "case_sensitive": False})
    assert insensitive.status_code == 200
    assert insensitive.json()["total"] == 1
    assert insensitive.json()["products"][0]["id"] == 1

    # Case-sensitive rejects lowercase 'anc', matches uppercase 'ANC'
    cs_miss = client.get("/api/products", params={"q": "anc", "case_sensitive": True})
    assert cs_miss.json()["total"] == 0

    cs_hit = client.get("/api/products", params={"q": "ANC", "case_sensitive": True})
    assert cs_hit.json()["total"] == 1
    assert cs_hit.json()["products"][0]["id"] == 1


def test_fr7_category_price_stock_filters_and_validation(client: TestClient) -> None:
    # Category + price range + in-stock
    res = client.get(
        "/api/products",
        params={"category": "Peripherals", "in_stock_only": True},
    )
    assert res.status_code == 200
    assert res.json()["total"] == 1
    assert res.json()["products"][0]["id"] == 6  # Keyboard (id=5) is out of stock

    price_res = client.get("/api/products", params={"min_price": 20, "max_price": 60})
    assert price_res.status_code == 200
    prices = [p["price"] for p in price_res.json()["products"]]
    assert all(20.0 <= pr <= 60.0 for pr in prices)

    # Validation: min_price > max_price rejected
    bad_range = client.get("/api/products", params={"min_price": 200, "max_price": 50})
    assert bad_range.status_code == 400

    # Validation: negative price rejected
    neg = client.get("/api/products", params={"min_price": -1})
    assert neg.status_code == 400


def test_fr8_deterministic_sorting(client: TestClient) -> None:
    asc = client.get("/api/products", params={"sort": "price_asc"}).json()["products"]
    assert asc[0]["price_cents"] == 1999
    assert asc[-1]["price_cents"] == 29999

    desc = client.get("/api/products", params={"sort": "price_desc"}).json()["products"]
    assert desc[0]["price_cents"] == 29999
    assert desc[-1]["price_cents"] == 1999

    names = [p["name"] for p in client.get("/api/products", params={"sort": "name_asc"}).json()["products"]]
    assert names == sorted(names, key=str.lower)
