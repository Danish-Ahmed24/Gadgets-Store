# Software Test Suites Specification

**Project:** Gadgets Store — Mini E-Commerce Storefront  
**Document Version:** 1.0  
**Scope:** 5 Dependent End-to-End Test Suites (`TS-01` – `TS-05`)  

| Team Member | Roll Number | Assigned Role |
| :--- | :---: | :--- |
| Danish Ahmed | 24K-3025 | Test Lead |
| Mohammad Shahzaib | 23I-3087 | Test Designer (Document Author) |
| Abdul Rafay Tariq | 24K-3061 | Test Executor |

---

## 1. Test Suites Overview

| Suite ID | Suite Name | Cases | Dependent Test Case Chain |
| :---: | :--- | :---: | :--- |
| **TS-01** | End-to-End Guest-to-Purchase Flow | 8 | `TC-01 → TC-09 → TC-11 → TC-18 → TC-26 → TC-39 → TC-40 → TC-08` |
| **TS-02** | Cart Persistence & Promo Lifecycle | 9 | `TC-06 → TC-18 → TC-25 → TC-26 → TC-27 → TC-29 → TC-30 → TC-31 → TC-08` |
| **TS-03** | Catalog Discovery, Search & Filter Flow | 8 | `TC-09 → TC-11 → TC-12 → TC-13 → TC-14 → TC-15 → TC-16 → TC-17` |
| **TS-04** | Inventory Boundary & Stock Ceiling Flow | 10 | `TC-06 → TC-10 → TC-21 → TC-19 → TC-20 → TC-22 → TC-23 → TC-24 → TC-38 → TC-39` |
| **TS-05** | Checkout Validation & Security Guard Flow | 10 | `TC-07 → TC-06 → TC-18 → TC-32 → TC-33 → TC-34 → TC-35 → TC-36 → TC-37 → TC-08` |

---

## 2. Dependent Test Suite Specifications (`TS-01` – `TS-05`)

| Field | Details |
| :--- | :--- |
| **Test Suite** | **TS-01: End-to-End Guest-to-Purchase Flow** |
| **Objective** | Verify the complete customer purchase journey from brand-new registration through product discovery, cart addition, promo discount, atomic checkout, post-order verification, and logout. |
| **Entry / Exit State** | **Entry:** BS-1 (Logged-Out Guest)<br>**Exit:** Logged-Out Guest with 1 completed order persisted & stock decremented |
| **Dependency Chain** | `TC-01 → TC-09 → TC-11 → TC-18 → TC-26 → TC-39 → TC-40 → TC-08` |
| **Ordered Test Cases** | 1. **TC-01**: Verify successful user registration with valid name, email, and password<br>2. **TC-09**: Verify catalog renders all 10 products with accurate prices, images, and stock badges<br>3. **TC-11**: Verify default case-insensitive search ('anc') matches uppercase 'ANC'<br>4. **TC-18**: Verify adding 1 in-stock item updates cart badge, drawer, and subtotal<br>5. **TC-26**: Verify applying valid promo code SAVE10 deducts 10% (-$15.00 on $149.99)<br>6. **TC-39**: Verify valid checkout deducts stock (2 -> 0), clears cart/promo, masks card, shows receipt<br>7. **TC-40**: Verify post-checkout catalog reflects decremented stock and Order History lists order<br>8. **TC-08**: Verify logout invalidates session and guest guard blocks cart/order access |
| **Stop-on-Failure Rule** | Strict sequential dependency: each test case relies on the session, cart, or order state produced by the preceding case. Failure at signup (TC-01), add-to-cart (TC-18), or checkout (TC-39) blocks all downstream cases in TS-01. |

| Field | Details |
| :--- | :--- |
| **Test Suite** | **TS-02: Cart Persistence & Promo Lifecycle** |
| **Objective** | Validate authenticated cart persistence across page reloads, multi-item management, valid/expired/normalized promo code handling, dynamic discount recalculation on quantity change, and clean promo removal. |
| **Entry / Exit State** | **Entry:** BS-1 (Logged-Out Guest)<br>**Exit:** Logged-Out Guest with empty cart & promo cleared |
| **Dependency Chain** | `TC-06 → TC-18 → TC-25 → TC-26 → TC-27 → TC-29 → TC-30 → TC-31 → TC-08` |
| **Ordered Test Cases** | 1. **TC-06**: Verify valid login (case-insensitive email) and session persistence after reload<br>2. **TC-18**: Verify adding 1 in-stock item updates cart badge, drawer, and subtotal<br>3. **TC-25**: Verify removing an item, clearing cart, and cart persistence across reload/re-login<br>4. **TC-26**: Verify applying valid promo code SAVE10 deducts 10% (-$15.00 on $149.99)<br>5. **TC-27**: Verify applying expired promo code EXPIRED20 is rejected as expired<br>6. **TC-29**: Verify promo code input trims whitespace and matches case-insensitively<br>7. **TC-30**: Verify updating cart item quantity dynamically recalculates active promo discount<br>8. **TC-31**: Verify removing promo code and removing last cart item reset discount to $0.00<br>9. **TC-08**: Verify logout invalidates session and guest guard blocks cart/order access |
| **Stop-on-Failure Rule** | Strict sequential dependency: login (TC-06) and item addition (TC-18) establish the authenticated cart required by all promo and recalculation cases (TC-26 through TC-31). |

| Field | Details |
| :--- | :--- |
| **Test Suite** | **TS-03: Catalog Discovery, Search & Filter Flow** |
| **Objective** | Verify guest storefront browsing, case-insensitive vs. case-sensitive search toggling, empty-state recovery, combined category and stock filtering, price range validation, and deterministic sorting. |
| **Entry / Exit State** | **Entry:** BS-1 (Logged-Out Guest)<br>**Exit:** BS-1 (Filters reset, all 10 products visible) |
| **Dependency Chain** | `TC-09 → TC-11 → TC-12 → TC-13 → TC-14 → TC-15 → TC-16 → TC-17` |
| **Ordered Test Cases** | 1. **TC-09**: Verify catalog renders all 10 products with accurate prices, images, and stock badges<br>2. **TC-11**: Verify default case-insensitive search ('anc') matches uppercase 'ANC'<br>3. **TC-12**: Verify case-sensitive search (Match Case checked) distinguishes 'anc' vs 'ANC'<br>4. **TC-13**: Verify unmatched search query displays clear empty-state message<br>5. **TC-14**: Verify category filter pill and In stock only toggle combine using logical AND<br>6. **TC-15**: Verify valid price range filter ($20 - $60) returns only products within bounds<br>7. **TC-16**: Verify invalid price filters (min > max and negative price) show validation error<br>8. **TC-17**: Verify deterministic sorting (Price Low-High, Price High-Low, Name A-Z) |
| **Stop-on-Failure Rule** | Sequential filter state dependency: catalog rendering (TC-09) must succeed first; each search/filter step verifies clean state reset before the next filter combination runs. |

| Field | Details |
| :--- | :--- |
| **Test Suite** | **TS-04: Inventory Boundary & Stock Ceiling Flow** |
| **Objective** | Validate end-to-end inventory protection across UI controls, zero/negative quantities, single and cumulative cart stock ceilings, atomic checkout conflict checks, and exact stock deduction. |
| **Entry / Exit State** | **Entry:** BS-1 (Logged-Out Guest)<br>**Exit:** MagCharge 3-in-1 Dock stock decremented to 0 (Out of Stock) |
| **Dependency Chain** | `TC-06 → TC-10 → TC-21 → TC-19 → TC-20 → TC-22 → TC-23 → TC-24 → TC-38 → TC-39` |
| **Ordered Test Cases** | 1. **TC-06**: Verify valid login (case-insensitive email) and session persistence after reload<br>2. **TC-10**: Verify out-of-stock product (stock = 0) disables Add-to-Cart control<br>3. **TC-21**: Verify adding an out-of-stock product (id = 5, stock = 0) is rejected<br>4. **TC-19**: Verify adding quantity 0 is rejected with validation error<br>5. **TC-20**: Verify adding negative quantity (-2) is rejected<br>6. **TC-22**: Verify single add request exceeding available stock (qty = 3, stock = 2) is rejected<br>7. **TC-23**: Verify cart quantity update recalculates subtotal and rejects 0 or > stock<br>8. **TC-24**: Verify repeated Add-to-Cart cannot exceed cumulative available stock (2 + 1 > 2)<br>9. **TC-38**: Verify checkout rejects empty cart and returns HTTP 409 when cart exceeds stock<br>10. **TC-39**: Verify valid checkout deducts stock (2 -> 0), clears cart/promo, masks card, shows receipt |
| **Stop-on-Failure Rule** | Strict sequential dependency: login (TC-06) unlocks cart mutations; cumulative boundary verification (TC-24) and checkout guard (TC-38) depend on exact prior cart and stock state before final deduction (TC-39). |

| Field | Details |
| :--- | :--- |
| **Test Suite** | **TS-05: Checkout Validation & Security Guard Flow** |
| **Objective** | Verify authentication rejection, every shipping and payment input boundary (required fields, phone, card number, CVV, expiry syntax, and past expiry dates), and post-logout guest route protection. |
| **Entry / Exit State** | **Entry:** BS-1 (Logged-Out Guest)<br>**Exit:** BS-1 (Logged-Out Guest; stock untouched on all rejected checkouts) |
| **Dependency Chain** | `TC-07 → TC-06 → TC-18 → TC-32 → TC-33 → TC-34 → TC-35 → TC-36 → TC-37 → TC-08` |
| **Ordered Test Cases** | 1. **TC-07**: Verify login rejects wrong password and unknown email with generic error<br>2. **TC-06**: Verify valid login (case-insensitive email) and session persistence after reload<br>3. **TC-18**: Verify adding 1 in-stock item updates cart badge, drawer, and subtotal<br>4. **TC-32**: Verify checkout rejects missing or too-short required shipping fields<br>5. **TC-33**: Verify phone validation boundaries (rejects 9 & 16 digits; accepts 10-15 digits)<br>6. **TC-34**: Verify card number length validation (rejects 15 & 17 digits; accepts 16 digits)<br>7. **TC-35**: Verify CVV validation (rejects 2 & 5 digits; accepts 3 or 4 digits)<br>8. **TC-36**: Verify card expiry syntax rejects invalid month (13/28) and bad format (1228)<br>9. **TC-37**: Verify checkout rejects expired past card expiry date (01/20) without deducting stock<br>10. **TC-08**: Verify logout invalidates session and guest guard blocks cart/order access |
| **Stop-on-Failure Rule** | Strict sequential dependency: valid login (TC-06) and adding an item (TC-18) are prerequisites for reaching Checkout; every negative checkout case (TC-32 to TC-37) must reject without modifying cart or stock before logout (TC-08). |
