# Gadgets Store — Mini E-Commerce Storefront (SQE Edition)

A lightweight, local-first tech gadget e-commerce web application built with **FastAPI**, **SQLite**, and modular **Vanilla HTML5 / CSS3 / ES Modules**, engineered specifically for **Software Quality Engineering (SQE)** manual testing, boundary value analysis, equivalence partitioning, and automated regression testing.

![Python](https://img.shields.io/badge/Python-3.10%2B-121212?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-233C6B?style=flat-square&logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Local--First-0F766E?style=flat-square&logo=sqlite&logoColor=white)
![Pytest](https://img.shields.io/badge/Tests-16%20Passing-166534?style=flat-square&logo=pytest&logoColor=white)

---

## Demo Screenshots

### Editorial Hero & Storefront Navigation
![Gadgets Store Hero & Catalog](docs/screenshots/01-hero-and-catalog.png)

### Product Catalog, Search (with Case-Sensitivity Toggle) & Filters
![Product Catalog Grid](docs/screenshots/02-catalog-grid.png)

### Slide-Over Shopping Cart Drawer & Promo Code Engine (`SAVE10`)
![Shopping Cart Drawer with Promo Applied](docs/screenshots/03-cart-drawer.png)

### Checkout Validation & Sticky Order Summary
![Checkout View](docs/screenshots/04-checkout.png)

### Order History & Built-In SQE Base-State Reset / Defect Flag Controls
![Order History and SQE Test Controls](docs/screenshots/05-orders-and-qa.png)

---

## Key Features

- **Authentication (`FR-1` – `FR-4`)**: Signup, login, logout, and persistent session cookies (`HttpOnly`, `SameSite=Lax`) backed by SQLite sessions and modern memory-hard **`hashlib.scrypt`** salted password hashing.
- **Product Catalog, Search & Filter (`FR-5` – `FR-8`)**: 10 auto-seeded tech gadgets with studio photography, stock badges (`In Stock`, `Low Stock`, `Out of Stock`), search with a **Match Case (`Aa`)** toggle, category pills, price-range filters with validation, in-stock filter, and deterministic sorting.
- **Shopping Cart (`FR-9` – `FR-12`)**: Persistent SQLite cart with integer-cent pricing (`price_cents`), quantity updates, item removal, clear cart, and stock-limit enforcement.
- **Promo Code Engine (`FR-13` – `FR-15`)**: Supports active (`SAVE10` — 10% off) and expired (`EXPIRED20`) seeded codes, dynamic discount recalculation on cart edits, and automatic cleanup on empty cart.
- **Atomic Checkout & Order History (`FR-16` – `FR-19`)**: Shipping and payment field validation, atomic SQLite transaction (`BEGIN IMMEDIATE`) stock verification & deduction, masked card storage (`•••• 4242` only — never stores full PAN/CVV), order confirmation receipts, and order history.
- **SQE Testing Harness (`BS-1` – `BS-6` & v1.0 Defect Toggles)**: Collapsible footer **SQE Test Controls** bar and `/api/testing/*` endpoints for 1-click resets to any of 6 deterministic Base States and live toggling between **Build v1.0** (3 subtle realistic edge-case defects enabled) and **Build v1.1** (all fixed).

---

## Local Setup Guide

### Prerequisites
- **Python 3.10+** (verified on Python 3.10 – 3.15)
- `pip` (bundled with Python)
- Zero external database, Docker, or Node.js build tools required.

### 1. Clone the Repository
```bash
git clone https://github.com/Danish-Ahmed24/Gadgets-Store.git
cd Gadgets-Store
```

### 2. Create & Activate a Virtual Environment (Recommended)

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Start the Application (Single Command)
```bash
python run.py
```

On first launch, `store.db` is automatically created and seeded with 10 products, 1 test user, and 2 promo codes.

- **Storefront UI**: http://127.0.0.1:8000
- **Interactive Swagger / OpenAPI Docs**: http://127.0.0.1:8000/docs

---

## Seeded Test Data

### Test User Account
| Field | Value |
| :--- | :--- |
| Full Name | `Alex Tester` |
| Email | `alex.tester@gadgets-store.test` |
| Password | `Password123` |

*(You can also click **"Fill Alex Tester credentials"** inside the Sign In modal.)*

### Promo Codes
| Code | Discount | Expires | Expected Behavior |
| :--- | :--- | :--- | :--- |
| `SAVE10` | `10%` off | `2027-12-31` | **Valid** — applies 10% discount to cart subtotal |
| `EXPIRED20` | `20%` off | `2025-12-31` | **Expired** — rejected with `"Promo code has expired."` |

### Seeded Products (10 Tech Gadgets)
| ID | SKU | Product | Category | Price | Stock | SQE Boundary Role |
| :---: | :--- | :--- | :--- | ---: | ---: | :--- |
| 1 | `GS-AUD-01` | ProNoise ANC Headphones | Audio | `$149.99` | `8` | Uppercase `ANC` search test |
| 2 | `GS-AUD-02` | PulseBuds Mini Earbuds | Audio | `$79.50` | `15` | `.50` cent rounding & `Pulse` prefix |
| 3 | `GS-WRB-01` | ChronoFit OLED Smartwatch | Wearables | `$229.00` | `5` | Uppercase `OLED` keyword |
| 4 | `GS-WRB-02` | PulseBand Fitness Tracker | Wearables | `$49.99` | `12` | Shared `Pulse` prefix multi-match |
| 5 | `GS-PER-01` | Quantum Mechanical Keyboard | Peripherals | `$129.99` | **`0`** | **Out-of-Stock boundary (`0`)** |
| 6 | `GS-PER-02` | GlidePro Wireless Mouse | Peripherals | `$64.99` | **`3`** | **Low-stock upper boundary (`3`)** |
| 7 | `GS-ACC-01` | MagCharge 3-in-1 Dock | Accessories | `$59.99` | **`2`** | **Low-stock (`2`)** — `BS-4` & `BUG-02` |
| 8 | `GS-ACC-02` | HyperLink USB-C 7-in-1 Hub | Accessories | `$34.99` | `20` | Mixed-case `USB-C` search |
| 9 | `GS-SMH-01` | NanoDash 4K Action Cam | Smart Home | `$299.99` | **`1`** | **Last-unit (`1`)** & max price |
| 10 | `GS-SMH-02` | LumiGlow RGB Smart Bulb | Smart Home | `$19.99` | `25` | Min price & `RGB` keyword |

---

## SQE Base States (`BS-1` – `BS-6`)

Reset instantly from the collapsible **SQE Test Controls** bar in the footer, or via API:

```bash
curl -X POST "http://127.0.0.1:8000/api/testing/reset?state=BS-3"
```

| Base State | Auth State | Cart & Promo | Catalog / Order State |
| :--- | :--- | :--- | :--- |
| **`BS-1`** | Logged-Out Guest | None | 10 seeded products at initial stock, 0 orders |
| **`BS-2`** | Signed in (`Alex Tester`) | Empty (`0` items), no promo | Initial stock, 0 orders |
| **`BS-3`** | Signed in (`Alex Tester`) | `1× ProNoise ANC Headphones` (`$149.99`) | Initial stock, 0 orders |
| **`BS-4`** | Signed in (`Alex Tester`) | `2× MagCharge 3-in-1 Dock` (at max stock) + `SAVE10` | Initial stock, 0 orders |
| **`BS-5`** | Signed in (`Alex Tester`) | Empty (`0` items) | Keyboard `stock=0`, Action Cam `stock=1` |
| **`BS-6`** | Signed in (`Alex Tester`) | Empty, promo cleared | 1 completed order (`GS-2026-0001`), Headphones `stock=7` |

---

## Build v1.0 Seeded Edge-Case Defects (`backend/bugs_config.py`)

Three subtle, realistic defects are enabled by default in **Build v1.0** so manual SQE test logs record genuine **Fail** outcomes. Toggle them off in [`backend/bugs_config.py`](backend/bugs_config.py) or live via the footer QA drawer to verify **Build v1.1** regression fixes:

| Bug ID | Module | Violated Rule | Defect Behavior in Build v1.0 |
| :--- | :--- | :---: | :--- |
| **`BUG-01`** | Promo Engine | `FR-14` | Promo lookup omits `.strip().upper()` — `"save10"` or `" SAVE10 "` fails with `404 Promo code not found`. |
| **`BUG-02`** | Shopping Cart | `FR-9` | `POST /api/cart/items` checks incoming `quantity <= stock` instead of `(existing + quantity) <= stock`, allowing cumulative stock bypass on repeated adds. |
| **`BUG-03`** | Checkout | `FR-16` | `card_expiry` validates `MM/YY` syntax only and omits past-date validation, accepting expired cards like `01/20`. |

---

## Project Structure

```text
Gadgets-Store/
├── run.py                      # Single-command launcher (Uvicorn on 127.0.0.1:8000)
├── requirements.txt            # Python dependencies
├── backend/
│   ├── main.py                 # FastAPI app, lifespan seeding, static serving
│   ├── database.py             # SQLite connection helper & 8-table schema DDL
│   ├── auth.py                 # scrypt hashing & HttpOnly SQLite session auth
│   ├── seed.py                 # Seed data + BS-1..BS-6 deterministic reset builders
│   ├── models.py               # Pydantic v2 request schemas & validators
│   ├── bugs_config.py          # Build v1.0 vs v1.1 edge-case defect flags
│   └── routers/
│       ├── auth_routes.py      # /api/auth/*
│       ├── product_routes.py   # /api/products/* & /api/categories
│       ├── cart_routes.py      # /api/cart/* & /api/cart/promo
│       ├── order_routes.py     # /api/orders/*
│       └── testing_routes.py   # /api/testing/reset & /api/testing/bugs
├── frontend/
│   ├── index.html              # Semantic HTML5 shell + native <dialog> overlays
│   ├── styles.css              # Paperpillar-inspired CSS design system
│   ├── assets/products/        # 10 local studio-lit gadget photographs
│   └── js/                     # Modular native ES Modules (api, state, auth, catalog, cart, checkout, orders, app)
├── docs/screenshots/           # Demo screenshots embedded in README
└── tests/                      # Pytest automated test suite (16 tests)
```

---

## API Endpoint Map

| Method | Endpoint | Auth | Purpose |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/auth/signup` | No | Register user (`201`, `409` duplicate, `422` validation) |
| `POST` | `/api/auth/login` | No | Sign in & issue `HttpOnly` session cookie |
| `POST` | `/api/auth/logout` | Opt | Invalidate session & clear cookie |
| `GET` | `/api/auth/me` | No | Check active session state |
| `GET` | `/api/products` | No | Search (`q`, `case_sensitive`), filter (`category`, `min_price`, `max_price`, `in_stock_only`), sort |
| `GET` | `/api/products/{id}` | No | Single product details |
| `GET` | `/api/categories` | No | Distinct catalog categories |
| `GET` | `/api/cart` | Yes | Current user cart with line totals, promo, & grand total |
| `POST` | `/api/cart/items` | Yes | Add product to cart |
| `PATCH` | `/api/cart/items/{product_id}` | Yes | Update cart item quantity |
| `DELETE` | `/api/cart/items/{product_id}` | Yes | Remove single cart item |
| `DELETE` | `/api/cart` | Yes | Clear entire cart & active promo |
| `POST` | `/api/cart/promo` | Yes | Apply promo code |
| `DELETE` | `/api/cart/promo` | Yes | Remove active promo code |
| `POST` | `/api/orders` | Yes | Validate shipping/payment & place order atomically |
| `GET` | `/api/orders` | Yes | List user's past orders |
| `POST` | `/api/testing/reset?state=BS-1..6` | No | Reset DB & session to specified Base State |
| `PATCH` | `/api/testing/bugs` | No | Toggle Build v1.0 defect flags live |

---

## Running Automated Tests

```bash
python -m pytest -v
```

- Verifies all **19 Functional Requirements (`FR-1` – `FR-19`)** on isolated temporary SQLite databases.
- Verifies all **6 Base States (`BS-1` – `BS-6`)**.
- Includes dedicated defect-reproduction tests (`tests/test_bugs_v1.py`) confirming `BUG-01`, `BUG-02`, and `BUG-03` reproduce deterministically in Build v1.0.
