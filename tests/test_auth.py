"""Automated tests for Module 1: Authentication (FR-1 through FR-4)."""

from fastapi.testclient import TestClient


def test_fr1_signup_success_and_duplicate_conflict(client: TestClient) -> None:
    res = client.post(
        "/api/auth/signup",
        json={"name": "Jamie QA", "email": "Jamie.QA@example.com", "password": "Secure123"},
    )
    assert res.status_code == 201
    data = res.json()
    assert data["authenticated"] is True
    assert data["user"]["email"] == "jamie.qa@example.com"
    assert "password_hash" not in data["user"]

    # Case-insensitive duplicate email rejected with 409
    dup = client.post(
        "/api/auth/signup",
        json={"name": "Jamie Clone", "email": "JAMIE.QA@example.com", "password": "Secure123"},
    )
    assert dup.status_code == 409


def test_fr1_signup_validation_rules(client: TestClient) -> None:
    # Bad email
    r1 = client.post(
        "/api/auth/signup",
        json={"name": "Valid Name", "email": "not-an-email", "password": "Password1"},
    )
    assert r1.status_code == 422
    assert "email" in r1.json()["field_errors"]

    # Short password (7 chars)
    r2 = client.post(
        "/api/auth/signup",
        json={"name": "Valid Name", "email": "ok@example.com", "password": "Pass123"},
    )
    assert r2.status_code == 422
    assert "password" in r2.json()["field_errors"]

    # Password missing digit
    r3 = client.post(
        "/api/auth/signup",
        json={"name": "Valid Name", "email": "ok@example.com", "password": "OnlyLetters"},
    )
    assert r3.status_code == 422

    # Short name (1 char)
    r4 = client.post(
        "/api/auth/signup",
        json={"name": "A", "email": "ok@example.com", "password": "Password1"},
    )
    assert r4.status_code == 422


def test_fr2_fr3_login_session_persistence_and_logout(client: TestClient) -> None:
    # Wrong password returns generic 401
    bad = client.post(
        "/api/auth/login",
        json={"email": "alex.tester@gadgets-store.test", "password": "WrongPassword9"},
    )
    assert bad.status_code == 401
    assert bad.json()["detail"] == "Invalid email or password."

    # Valid seeded user login (case-insensitive email)
    ok = client.post(
        "/api/auth/login",
        json={"email": "ALEX.TESTER@gadgets-store.test", "password": "Password123"},
    )
    assert ok.status_code == 200
    assert ok.json()["user"]["name"] == "Alex Tester"

    # Session persists via /api/auth/me
    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json()["authenticated"] is True

    # Logout clears session
    out = client.post("/api/auth/logout")
    assert out.status_code == 200
    me_after = client.get("/api/auth/me")
    assert me_after.json()["authenticated"] is False


def test_fr4_protected_routes_require_auth(client: TestClient) -> None:
    assert client.get("/api/cart").status_code == 401
    assert client.post("/api/cart/items", json={"product_id": 1, "quantity": 1}).status_code == 401
    assert client.get("/api/orders").status_code == 401
