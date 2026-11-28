<p align="center">
  <img src="docs/screenshots/brand-banner.png" alt="Gadgets Store - Local-First Hardware Storefront" width="760">
</p>

<p align="center">
  <strong>A local-first everyday hardware e-commerce storefront built with FastAPI, SQLite, and modular Vanilla HTML5 / CSS3 / ES Modules.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-1B1B1B?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/FastAPI-0.115%2B-ED3833?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/SQLite-Local--First-146C43?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite Local-First">
  <img src="https://img.shields.io/badge/Tests-13%20Passing-146C43?style=flat-square&logo=pytest&logoColor=white" alt="13 Tests Passing">
</p>

---

## Visual Tour

### 1. Editorial Storefront & Modern Filter Bar
Monumental Swiss masthead (`GADGETS STORE`), custom geometric `[G]` monogram logo and favicon (`frontend/assets/brand/`), category filter strip, and a uniform 40px search, price-range, stock, and sort toolbar.

![Gadgets Store Masthead and Filter Bar](docs/screenshots/01-storefront-editorial.png)

### 2. Curated Product Grid & Real-Time Stock Boundaries
All 10 studio-lit hardware items with category tags, deterministic inventory badges (`In Stock`, `Low Stock`, `Out of Stock`), quantity selectors, and instant cart controls.

![Product Catalog Grid](docs/screenshots/02-product-grid.png)

### 3. Slide-Over Shopping Bag & Promo Engine (`SAVE10`)
Native `<dialog>` drawer with persistent SQLite cart items, stock-cap enforcement, and live promo-code discount recalculation.

![Shopping Bag Drawer with SAVE10](docs/screenshots/03-shopping-bag.png)

### 4. Architectural Two-Column Checkout & Sticky Summary
Shipping and payment form validation paired with a sticky order breakdown and atomic SQLite transaction stock deduction (`BEGIN IMMEDIATE`).

![Checkout View](docs/screenshots/04-checkout-summary.png)

### 5. Order History & Deterministic Test State Reset (`BS-1` to `BS-6`)
Receipt history showing masked card digits alongside a collapsible footer reset panel for deterministic 1-click baseline restoration.

![Order History and Test State Reset Controls](docs/screenshots/05-order-history.png)

---

## Brand Identity Assets

Custom SVG and raster identity files live in [`frontend/assets/brand/`](frontend/assets/brand):

| Asset | Purpose | Format |
| :--- | :--- | :--- |
| [`logo-mark.svg`](frontend/assets/brand/logo-mark.svg) | Header brand monogram (`#1B1B1B` / `#F2EFEB` / `#ED3833`) | `64x64` SVG |
| [`logo-full.svg`](frontend/assets/brand/logo-full.svg) | Horizontal brand lockup banner | `760x156` SVG |
| [`favicon.svg`](frontend/assets/brand/favicon.svg) | Crisp modern browser tab icon | `32x32` SVG |
| [`favicon.ico`](frontend/assets/brand/favicon.ico) | Legacy/desktop multi-size icon (`16px`, `32px`, `48px`) | ICO |
| [`apple-touch-icon.png`](frontend/assets/brand/apple-touch-icon.png) | High-DPI mobile home screen icon | `180x180` PNG |

---

## Key Features

- **Authentication (`FR-1` to `FR-4`)**: Signup, login, logout, and persistent session cookies (`HttpOnly`, `SameSite=Lax`) backed by SQLite sessions and salted **`hashlib.scrypt`** password hashing.
- **Product Catalog, Search & Filters (`FR-5` to `FR-8`)**: 10 seeded hardware items with custom studio photography, stock badges (`In Stock`, `Low Stock`, `Out of Stock`), search with a **Match Case (`Aa`)** toggle, category tabs, numeric price-range bounds, in-stock toggle, and deterministic sorting.
- **Persistent Cart Drawer (`FR-9` to `FR-12`)**: Integer-cent arithmetic (`price_cents`), quantity controls, single-item removal, clear bag, and available-stock validation.
- **Promo Code Engine (`FR-13` to `FR-15`)**: Supports active (`SAVE10`: 10% off) and expired (`EXPIRED20`) promo codes with case/whitespace normalization and live recalculation.
- **Atomic Checkout & Order History (`FR-16` to `FR-19`)**: Strict field-level validation, atomic SQLite stock verification and deduction, masked card storage (`•••• 4242` only, never storing PAN/CVV), confirmation receipts, and order history.
- **Base State Reset Utility (`BS-1` to `BS-6`)**: Collapsible footer **Test State Reset** panel and `POST /api/testing/reset` endpoint for 1-click resets across 6 deterministic test baselines.

---

## Local Setup Guide

### Prerequisites
- **Python 3.10+** (verified on Python 3.10 to 3.15)
- No external database, Docker, or Node.js build step required.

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

### 4. Start the Application
```bash
python run.py
```

On first launch, `store.db` is automatically created and seeded with 10 products, 1 demo user, and 2 promo codes.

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
| `SAVE10` | `10%` off | `2027-12-31` | **Valid**: applies 10% discount to cart subtotal |
| `EXPIRED20` | `20%` off | `2025-12-31` | **Expired**: rejected with `"Promo code has expired."` |

### Seeded Products (10 Tech Gadgets)
| ID | SKU | Product | Category | Price | Stock | Boundary Role |
| :---: | :--- | :--- | :--- | ---: | ---: | :--- |
| 1 | `GS-AUD-01` | ProNoise ANC Headphones | Audio | `$149.99` | `8` | Uppercase `ANC` search check |
| 2 | `GS-AUD-02` | PulseBuds Mini Earbuds | Audio | `$79.50` | `15` | `.50` cent rounding & `Pulse` prefix |
| 3 | `GS-WRB-01` | ChronoFit OLED Smartwatch | Wearables | `$229.00` | `5` | Uppercase `OLED` keyword |
| 4 | `GS-WRB-02` | PulseBand Fitness Tracker | Wearables | `$49.99` | `12` | Shared `Pulse` prefix multi-match |
| 5 | `GS-PER-01` | Quantum Mechanical Keyboard | Peripherals | `$129.99` | **`0`** | **Out-of-Stock boundary (`0`)** |
| 6 | `GS-PER-02` | GlidePro Wireless Mouse | Peripherals | `$64.99` | **`3`** | **Low-stock upper boundary (`3`)** |
| 7 | `GS-ACC-01` | MagCharge 3-in-1 Dock | Accessories | `$59.99` | **`2`** | **Low-stock (`2`)**, used in `BS-4` |
| 8 | `GS-ACC-02` | HyperLink USB-C 7-in-1 Hub | Accessories | `$34.99` | `20` | Mixed-case `USB-C` search |
| 9 | `GS-SMH-01` | NanoDash 4K Action Cam | Smart Home | `$299.99` | **`1`** | **Last-unit (`1`)** & max price |
| 10 | `GS-SMH-02` | LumiGlow RGB Smart Bulb | Smart Home | `$19.99` | `25` | Min price & `RGB` keyword |

---

## Test Base States (`BS-1` to `BS-6`)

Reset anytime via the footer **Test State Reset** drawer or `curl`:

```bash
curl -X POST "http://127.0.0.1:8000/api/testing/reset?state=BS-3"
```

| Base State | Auth State | Cart & Promo | Catalog / Order State |
| :--- | :--- | :--- | :--- |
| **`BS-1`** | Logged-Out Guest | None | 10 seeded products at initial stock, 0 orders |
| **`BS-2`** | Signed in (`Alex Tester`) | Empty (`0` items), no promo | Initial stock, 0 orders |
| **`BS-3`** | Signed in (`Alex Tester`) | `1x ProNoise ANC Headphones` (`$149.99`) | Initial stock, 0 orders |
| **`BS-4`** | Signed in (`Alex Tester`) | `2x MagCharge 3-in-1 Dock` (at max stock) + `SAVE10` | Initial stock, 0 orders |
| **`BS-5`** | Signed in (`Alex Tester`) | Empty (`0` items) | Keyboard `stock=0`, Action Cam `stock=1` |
| **`BS-6`** | Signed in (`Alex Tester`) | Empty, promo cleared | 1 completed order (`GS-2026-0001`), Headphones `stock=7` |

---

## Project Structure

```text
Gadgets-Store/
├── run.py                      # Single-command launcher (Uvicorn on 127.0.0.1:8000)
├── requirements.txt            # Python dependencies
├── backend/
│   ├── main.py                 # FastAPI app, lifespan seeding, static & favicon routes
│   ├── database.py             # SQLite connection helper & 8-table schema DDL
│   ├── auth.py                 # scrypt hashing & HttpOnly SQLite session auth
│   ├── seed.py                 # Seed data + BS-1..BS-6 deterministic reset builders
│   ├── models.py               # Pydantic v2 request schemas & validators
│   └── routers/
│       ├── auth_routes.py      # /api/auth/*
│       ├── product_routes.py   # /api/products/* & /api/categories
│       ├── cart_routes.py      # /api/cart/* & /api/cart/promo
│       ├── order_routes.py     # /api/orders/*
│       └── testing_routes.py   # /api/testing/reset (Base State helper)
├── frontend/
│   ├── index.html              # Semantic HTML5 shell + native <dialog> overlays
│   ├── styles.css              # Editorial lookbook stylesheet & 40px filter bar
│   ├── assets/
│   │   ├── brand/              # Custom vector logos & favicons (SVG, ICO, PNG)
│   │   └── products/           # 10 local studio-lit gadget photographs
│   └── js/                     # Native ES Modules (api, state, auth, catalog, cart, checkout, orders, app)
├── docs/
│   ├── screenshots/            # Brand banner & 5 UI screenshots for README
│   └── sqe/                    # Test Plan, Test Cases, Test Suites & Execution Log
└── tests/                      # Pytest automated test suite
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

---

## Running Automated Tests

```bash
python -m pytest -v
```

- Verifies all **19 Functional Requirements (`FR-1` to `FR-19`)** on isolated temporary SQLite databases.
- Verifies all **6 Base States (`BS-1` to `BS-6`)**.
