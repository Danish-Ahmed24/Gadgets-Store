# Software Test Plan

**Project:** Gadgets Store — Mini E-Commerce Storefront  
**Document Version:** 1.0  

| Team Member | Roll Number | Role |
| :--- | :---: | :--- |
| Danish Ahmed | 24K-3025 | Test Lead |
| Mohammad Shahzaib | 23I-3087 | Test Designer |
| Abdul Rafay Tariq | 24K-3061 | Test Executor |

---

## 1. Purpose

**Gadgets Store** is a local-first web-based Mini E-Commerce Storefront built with Python (FastAPI), SQLite, and modular Vanilla HTML5/CSS3/JavaScript. The application enables customers to register and authenticate accounts, browse and search a catalog of tech gadgets with category/price/stock filters, manage a persistent shopping cart, apply promotional discount codes, and complete orders with shipping/payment validation and automatic inventory deduction.

The purpose of this Test Plan is to define the scope, strategy, environment, schedule, acceptance criteria, and team responsibilities required to systematically verify all **19 Functional Requirements (`FR-1` – `FR-19`)** across five core modules:

1. **Authentication (`FR-1` – `FR-4`)** — Signup, login, logout, session persistence, and guest access guards.
2. **Product Catalog, Search & Filter (`FR-5` – `FR-8`)** — Product display, case-insensitive/case-sensitive search, category/price/stock filtering, and deterministic sorting.
3. **Shopping Cart (`FR-9` – `FR-12`)** — Add/update/remove items, stock-limit enforcement, cart persistence, and integer-cent total recalculation.
4. **Promo Code Engine (`FR-13` – `FR-15`)** — Valid/expired/unknown promo validation, discount math, removal, and dynamic recalculation.
5. **Checkout & Order Confirmation (`FR-16` – `FR-19`)** — Shipping and payment form validation, atomic stock deduction, order receipt confirmation, and order history.

---

## 2. Features to Be Tested

### 2.1 Base States Catalog (`BS-1` – `BS-6`)

Every test case starts from one of six deterministic **Base States** to guarantee repeatability and isolation between executions. Each state can be restored cleanly via the footer **Test State Reset** control or `POST /api/testing/reset?state=BS-X`.

| Base State | Name | Auth / Session State | Cart & Promo State | Catalog & Order State |
| :---: | :--- | :--- | :--- | :--- |
| **BS-1** | Logged-Out Guest | No active session cookie | No active cart | 10 seeded products at initial stock; 0 orders |
| **BS-2** | Logged-In Empty Cart | Signed in as `alex.tester@gadgets-store.test` (`Password123`) | 0 items; no promo applied | 10 seeded products at initial stock; 0 orders |
| **BS-3** | Logged-In Cart (1 Item) | Signed in as `Alex Tester` | 1× `ProNoise ANC Headphones` (`$149.99`, stock `8`); no promo | Initial stock intact; 0 orders |
| **BS-4** | Logged-In Max-Stock Cart + Promo | Signed in as `Alex Tester` | 2× `MagCharge 3-in-1 Dock` (`$59.99`, stock `2` — at max stock); `SAVE10` active (`-$12.00`) | Initial stock intact; 0 orders |
| **BS-5** | Out-of-Stock & Low-Stock Focus | Signed in as `Alex Tester` | 0 items; no promo | `Quantum Mechanical Keyboard` (`stock = 0`); `NanoDash 4K Action Cam` (`stock = 1`) |
| **BS-6** | Post-Checkout Completed Order | Signed in as `Alex Tester` | 0 items; promo cleared | 1 confirmed order (`GS-2026-0001`, 1× Headphones); Headphones stock decremented `8 → 7` |

### 2.2 Master Test Case Catalog (`TC-01` – `TC-40`)

All **40 functional test cases** scheduled for execution are cataloged below, mapped to their corresponding Functional Requirement, Base State, and Black-Box design technique.

| ID | Module | Test Case Title | Req ID | Base State | Design Technique |
| :---: | :--- | :--- | :---: | :---: | :--- |
| TC-01 | Authentication | Verify successful user registration with valid name, email, and password | FR-1 | BS-1 | ECP (Valid) |
| TC-02 | Authentication | Verify signup rejects invalid email format | FR-1 | BS-1 | ECP (Invalid) |
| TC-03 | Authentication | Verify signup rejects password shorter than 8 characters (7-char boundary) | FR-1 | BS-1 | BVA |
| TC-04 | Authentication | Verify signup rejects password missing a numeric digit | FR-1 | BS-1 | ECP (Invalid) |
| TC-05 | Authentication | Verify signup rejects duplicate email case-insensitively with HTTP 409 | FR-1 | BS-1 | Negative |
| TC-06 | Authentication | Verify valid login (case-insensitive email) and session persistence across page reload | FR-2, FR-3 | BS-1 | State Transition |
| TC-07 | Authentication | Verify login rejects wrong password and unknown email with generic error | FR-2 | BS-1 | Negative / Security |
| TC-08 | Authentication | Verify logout invalidates session and guest guard blocks cart/order access | FR-3, FR-4 | BS-2 | State Transition |
| TC-09 | Product Catalog | Verify catalog renders all 10 products with accurate prices, images, and stock badges | FR-5 | BS-1 | Positive |
| TC-10 | Product Catalog | Verify out-of-stock product (`stock = 0`) disables Add-to-Cart control | FR-5 | BS-5 | BVA |
| TC-11 | Product Catalog | Verify default case-insensitive search (`anc`) matches uppercase `ANC` | FR-6 | BS-1 | Positive |
| TC-12 | Product Catalog | Verify case-sensitive search (`Match Case` checked) distinguishes `anc` vs `ANC` | FR-6 | BS-1 | Decision Table |
| TC-13 | Product Catalog | Verify unmatched search query displays clear empty-state message | FR-6 | BS-1 | Negative |
| TC-14 | Product Catalog | Verify category filter pill and `In stock only` toggle combine using logical AND | FR-7 | BS-1 | Decision Table |
| TC-15 | Product Catalog | Verify valid price range filter (`$20` – `$60`) returns only products within bounds | FR-7 | BS-1 | BVA |
| TC-16 | Product Catalog | Verify invalid price filters (`min > max` and negative price) show validation error | FR-7 | BS-1 | Negative / BVA |
| TC-17 | Product Catalog | Verify deterministic sorting (Price Low–High, Price High–Low, Name A–Z) | FR-8 | BS-1 | Positive |
| TC-18 | Shopping Cart | Verify adding 1 in-stock item updates cart badge, drawer, and subtotal | FR-9, FR-12 | BS-2 | Positive |
| TC-19 | Shopping Cart | Verify adding quantity `0` is rejected with validation error | FR-9 | BS-2 | BVA |
| TC-20 | Shopping Cart | Verify adding negative quantity (`-2`) is rejected | FR-9 | BS-2 | BVA / Negative |
| TC-21 | Shopping Cart | Verify adding an out-of-stock product (`id = 5`, `stock = 0`) is rejected | FR-9 | BS-5 | Negative |
| TC-22 | Shopping Cart | Verify single add request exceeding available stock (`qty = 3`, `stock = 2`) is rejected | FR-9 | BS-2 | BVA |
| TC-23 | Shopping Cart | Verify cart quantity update recalculates subtotal and rejects `0` or `> stock` | FR-10, FR-12 | BS-3 | BVA |
| TC-24 | Shopping Cart | Verify repeated Add-to-Cart cannot exceed cumulative available stock (`2 + 1 > 2`) | FR-9 | BS-4 | BVA / Stateful |
| TC-25 | Shopping Cart | Verify removing an item, clearing cart, and cart persistence across reload/re-login | FR-11, FR-12 | BS-3 | State Transition |
| TC-26 | Promo Engine | Verify applying valid promo code `SAVE10` deducts 10% (`-$15.00` on `$149.99`) | FR-13 | BS-3 | Positive |
| TC-27 | Promo Engine | Verify applying expired promo code `EXPIRED20` is rejected as expired | FR-14 | BS-3 | Negative |
| TC-28 | Promo Engine | Verify unknown code (`FAKE99`) and promo application on empty cart are rejected | FR-14 | BS-2 / BS-3 | Negative |
| TC-29 | Promo Engine | Verify promo code input trims leading/trailing whitespace and matches case-insensitively | FR-14 | BS-3 | ECP (Input Norm.) |
| TC-30 | Promo Engine | Verify updating cart item quantity dynamically recalculates active promo discount | FR-15 | BS-3 | State Transition |
| TC-31 | Promo Engine | Verify removing promo code and removing last cart item reset discount to `$0.00` | FR-15 | BS-4 | State Transition |
| TC-32 | Checkout & Orders | Verify checkout rejects missing or too-short required shipping fields | FR-16 | BS-3 | Negative |
| TC-33 | Checkout & Orders | Verify phone number boundary validation (rejects 9 & 16 digits; accepts 10–15 digits) | FR-16 | BS-3 | BVA |
| TC-34 | Checkout & Orders | Verify card number length validation (rejects 15 & 17 digits; accepts 16 digits) | FR-16 | BS-3 | BVA |
| TC-35 | Checkout & Orders | Verify CVV validation (rejects 2 & 5 digits; accepts 3 or 4 digits) | FR-16 | BS-3 | BVA |
| TC-36 | Checkout & Orders | Verify card expiry syntax validation rejects invalid month (`13/28`) and bad format (`1228`) | FR-16 | BS-3 | ECP (Invalid) |
| TC-37 | Checkout & Orders | Verify checkout rejects expired past card expiry date (`01/20`) without deducting stock | FR-16 | BS-3 | BVA (Temporal) |
| TC-38 | Checkout & Orders | Verify checkout rejects empty cart and returns HTTP 409 when cart exceeds current stock | FR-17 | BS-2 / BS-4 | Negative |
| TC-39 | Checkout & Orders | Verify valid checkout deducts stock (`2 → 0`), clears cart/promo, masks card, and shows receipt | FR-17, FR-18 | BS-4 | E2E Positive |
| TC-40 | Checkout & Orders | Verify post-checkout catalog reflects decremented stock and Order History displays order | FR-19 | BS-6 | State Transition |

---

## 3. Features Not to Be Tested

### 3.1 Excluded System & Non-Functional Areas
- **Live Third-Party Payment Gateway Processing**: Checkout operates in local test mode (validates format/length/expiry and stores only last 4 digits); real Stripe/PayPal settlement is out of scope.
- **Transactional Email & SMS Notifications**: Confirmation emails and password-reset emails are not part of the local-first architecture.
- **Performance, Load & Stress Testing**: Concurrent multi-user stress testing and throughput benchmarking are excluded.
- **Admin Inventory CRUD Dashboard**: Product creation/deletion via an admin UI is excluded (inventory is seeded via SQLite startup).
- **Third-Party OAuth / Social Sign-In**: Only email/password authentication is implemented.
- **Native Mobile Applications (iOS / Android)**: Testing covers desktop and responsive browser viewports only.

### 3.2 Written Test Cases Excluded From Execution
- **None.** 100% of the 40 cataloged test cases (`TC-01` – `TC-40`) are scheduled for execution.

---

## 4. Approach

Testing follows a structured **Dual-Cycle Black-Box Testing** methodology:

### 4.1 Testing Cycles
1. **Cycle 1 — Functional Test Execution (Build v1.0)**: Execute all 40 test cases (`TC-01` – `TC-40`) and dependent End-to-End Test Suites manually across Mozilla Firefox and Google Chrome/Chromium. Every actual output is recorded in the Excel Test Log Report alongside Pass/Fail status. Any failures are documented as defect reports and prioritized.
2. **Cycle 2 — Regression & Verification (Build v1.1)**: Following defect remediation by development, re-execute all previously failed test cases plus regression tests across impacted modules to confirm fixes introduce no side effects.

### 4.2 Test Design Techniques
- **Equivalence Class Partitioning (ECP)**: Partition valid and invalid inputs for emails, passwords, promo codes, shipping fields, and card expiry formats.
- **Boundary Value Analysis (BVA)**: Probe exact edges — password length (`7` vs `8`), stock limits (`0`, `1`, `2`, `stock + 1`), quantities (`-2`, `0`, `1`), phone digits (`9`, `10`, `15`, `16`), card digits (`15`, `16`, `17`), CVV (`2`, `3`, `4`, `5`), and temporal expiry dates.
- **Decision Table Testing**: Validate logical combinations such as search query × `Match Case` checkbox and category filter × `In stock only` × price range.
- **State Transition Testing**: Verify lifecycle transitions (`Guest → Logged In → Cart Populated → Promo Applied → Checkout → Order Confirmed → Stock Decremented → Logged Out`) and session/cart persistence across page reloads.
- **End-to-End Test Suites**: Execute chained multi-case flows (e.g., Login → Browse/Add → Apply Promo → Checkout → Order History → Logout).

### 4.3 Defect Severity Classification
| Severity | Definition | Example |
| :--- | :--- | :--- |
| **Critical** | Application crash, server startup failure, data loss, or complete blocker preventing checkout/login. | Server HTTP 500 on checkout or database corruption. |
| **High** | Core business rule violated or major validation bypass affecting financial/inventory accuracy. | Stock ceiling bypassed on repeat add-to-cart; expired credit card accepted. |
| **Medium** | Functional defect with a partial workaround affecting usability or input handling. | Valid promo code rejected due to leading/trailing whitespace or lowercase input. |
| **Low** | Minor cosmetic misalignment, wording typo, or non-blocking visual glitch. | Minor label padding inconsistency on narrow viewport. |

---

## 5. Suspension Criteria and Resumption Requirements

### 5.1 Suspension Criteria
Testing shall be immediately suspended by the Test Lead if any of the following conditions occur:
1. **Application Unavailable**: Local FastAPI/Uvicorn server fails to start or `GET /api/health` fails to return HTTP `200 OK`.
2. **Database Initialization Failure**: SQLite database (`store.db`) fails schema creation, foreign-key enforcement, or baseline seeding (`BS-1` – `BS-6`).
3. **Authentication Blocker**: Login or session cookies fail completely, blocking all authenticated cart, promo, and checkout test cases (`TC-18` – `TC-40`).
4. **High Blocking Rate**: Unhandled HTTP `500 Internal Server Error` or fatal JavaScript runtime errors block more than **20%** (≥ 8 test cases) of the active execution cycle.

### 5.2 Resumption Requirements
Suspended testing may resume only after all of the following conditions are verified:
1. Root cause of the blocking defect is identified, patched, and deployed in a new build.
2. `GET /api/health` returns `200 OK` and database resets cleanly across `BS-1` – `BS-6`.
3. A smoke test covering Login, Catalog Load, Add-to-Cart, and Checkout passes with zero browser console errors.
4. Test Lead (`Danish Ahmed`) formally approves resumption.

---

## 6. Environmental Needs

| Category | Specification |
| :--- | :--- |
| **Hardware** | Standard x64 workstation/laptop, minimum 8 GB RAM, 500 MB free disk space |
| **Operating System** | Windows 11 (64-bit) |
| **Backend Runtime** | Python 3.10+ (tested on Python 3.15.0), FastAPI, Uvicorn, Pydantic v2 |
| **Database** | SQLite 3 (local auto-seeded database file `store.db`, `PRAGMA foreign_keys = ON`) |
| **Network** | Local loopback interface (`http://127.0.0.1:8000`) — zero external internet required at runtime |
| **Web Browsers** | Mozilla Firefox (latest) and Google Chrome / Chromium (latest) |
| **Viewport Sizes** | Desktop (`1440 × 900`) and Mobile Responsive (`390 × 844`) |
| **Testing & Reporting Tools** | Browser DevTools (Console & Network inspector), Microsoft Excel (`.xlsx` Test Log Report), Swagger UI (`/docs`) |

---

## 7. Schedule

Testing is structured across a **7-day schedule** from **November 23, 2026** through **November 29, 2026**:

| Milestone | Target Date | Responsible | Deliverable / Exit Output |
| :--- | :--- | :--- | :--- |
| **M1:** Test Plan & Environment Setup | Nov 23, 2026 | Danish Ahmed | Approved Test Plan (v1.0); verified local server & DB seed |
| **M2:** Test Case & Test Suite Authoring | Nov 24, 2026 | Mohammad Shahzaib | Detailed `TC-01` – `TC-40` specifications & chained Test Suites |
| **M3:** Cycle 1 Execution — Modules 1–3 (Build v1.0) | Nov 25, 2026 | Abdul Rafay Tariq | Execution of `TC-01` – `TC-25`; initial Test Log entries |
| **M4:** Cycle 1 Execution — Modules 4–5 & Defect Triage | Nov 26, 2026 | Abdul Rafay Tariq, Danish Ahmed | Execution of `TC-26` – `TC-40`; prioritized Build v1.0 defect list |
| **M5:** Defect Remediation (Build v1.1) | Nov 27, 2026 | Danish Ahmed, Mohammad Shahzaib | Patched Build v1.1 verified via smoke tests |
| **M6:** Cycle 2 Regression Testing (Build v1.1) | Nov 28, 2026 | Abdul Rafay Tariq, Mohammad Shahzaib | Regression re-test of all failed & adjacent test cases |
| **M7:** Final Excel Test Log & QA Sign-Off | Nov 29, 2026 | All Team Members | Finalized Excel Test Log Report & Release Sign-Off |

---

## 8. Acceptance Criteria

Gadgets Store shall be considered ready for final release only when all objective quality gates below are met:

1. **Execution Completeness**: **100%** of planned test cases (`40 / 40`) have been executed and logged with actual observed results.
2. **Defect Thresholds**:
   - **Critical Defects Open**: `0`
   - **High Defects Open**: `0`
   - **Medium Defects Open**: `0` (on final regression Build v1.1)
   - **Low Defects Open**: `≤ 1` (non-blocking cosmetic only)
3. **Pass Rate**: Minimum **95%** overall pass rate required; **100% (`40 / 40 Pass`)** achieved on Build v1.1 regression.
4. **Requirement Coverage**: **100%** of Functional Requirements (`FR-1` – `FR-19`) mapped to at least one passing test case.
5. **Cross-Browser Verification**: Core catalog, cart, and checkout flows verified on both **Mozilla Firefox** and **Google Chrome / Chromium** with `0` uncaught JavaScript console errors and `0` broken product images.
6. **Team Sign-Off**: Formal review and sign-off completed by all three team roles below.

| Role | Name | Roll Number | Status | Signature / Date |
| :--- | :--- | :---: | :---: | :--- |
| Test Lead | Danish Ahmed | 24K-3025 | Pending / Approved | ____________________ |
| Test Designer | Mohammad Shahzaib | 23I-3087 | Pending / Approved | ____________________ |
| Test Executor | Abdul Rafay Tariq | 24K-3061 | Pending / Approved | ____________________ |

---

## 9. Roles and Responsibilities

| Role | Team Member | Roll Number | Responsibilities |
| :--- | :--- | :---: | :--- |
| **Test Lead** | Danish Ahmed | 24K-3025 | Authors and maintains the Test Plan; provisions and validates the test environment; enforces suspension/resumption rules; tracks daily schedule milestones; triages defects from Cycle 1; coordinates Build v1.1 fixes; provides final QA release sign-off. |
| **Test Designer** | Mohammad Shahzaib | 23I-3087 | Analyzes all 19 Functional Requirements (`FR-1` – `FR-19`); defines deterministic Base States (`BS-1` – `BS-6`); authors all 40 detailed test cases (`TC-01` – `TC-40`) applying ECP, BVA, Decision Table, and State Transition techniques; constructs dependent End-to-End Test Suites; reviews regression coverage. |
| **Test Executor** | Abdul Rafay Tariq | 24K-3061 | Executes all manual test cases and Test Suites across Firefox and Chromium during Cycle 1 (Build v1.0) and Cycle 2 (Build v1.1); resets Base States between tests; documents test data, actual results, and Pass/Fail status in the Excel Test Log Report; captures reproducible steps for every failed case. |
