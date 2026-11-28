# Software Test Cases Specification

**Project:** Gadgets Store — Mini E-Commerce Storefront  
**Document Version:** 1.0  
**Scope:** 40 Detailed Test Cases (`TC-01` – `TC-40`) mapped to `FR-1` – `FR-19`  

| Team Member | Roll Number | Assigned Role |
| :--- | :---: | :--- |
| Danish Ahmed | 24K-3025 | Test Lead |
| Mohammad Shahzaib | 23I-3087 | Test Designer (Document Author) |
| Abdul Rafay Tariq | 24K-3061 | Test Executor |

---

## 1. Functional Requirements Quick-Reference (`FR-1` – `FR-19`)

| FR ID | Module | Requirement | Acceptance Rules |
| :---: | :--- | :--- | :--- |
| **FR-1** | Authentication | User Registration (Signup) | Bullet 1: Full Name is required and must be 2 to 50 trimmed characters.<br>Bullet 2: Email must match valid email syntax and is enforced unique case-insensitively (409 Conflict on duplicate).<br>Bullet 3: Password must be 8 to 64 characters and contain at least one letter and one numeric digit.<br>Bullet 4: Successful registration hashes the password with salted scrypt, sets an HttpOnly session cookie, and signs the user in. |
| **FR-2** | Authentication | User Login | Bullet 1: Matches email case-insensitively and verifies scrypt password hash.<br>Bullet 2: Invalid password or unrecognized email returns HTTP 401 with generic error 'Invalid email or password.' (no user enumeration).<br>Bullet 3: Successful login issues an HttpOnly session cookie and updates header to show user name. |
| **FR-3** | Authentication | Logout & Session Persistence | Bullet 1: Reloading the browser while signed in restores the authenticated session via GET /api/auth/me.<br>Bullet 2: Signing out invalidates the server-side session token, clears the cookie, and returns UI to guest state (BS-1). |
| **FR-4** | Authentication | Protected Resource Guard | Bullet 1: Unauthenticated requests to /api/cart/* and /api/orders/* return HTTP 401 Unauthorized.<br>Bullet 2: In the UI, guest users clicking Add to Cart or Cart are prompted to sign in via the Auth modal. |
| **FR-5** | Product Catalog | Product Catalog Display | Bullet 1: Displays all 10 seeded tech gadgets with name, category, description, formatted price ($XX.XX), photo, and stock badge.<br>Bullet 2: Stock badges reflect thresholds: In Stock (stock >= 4), Low Stock (1 to 3), and Out of Stock (stock == 0).<br>Bullet 3: Products with stock == 0 disable the quantity input and Add to Cart button. |
| **FR-6** | Product Catalog | Product Search & Case-Sensitivity Toggle | Bullet 1: Default search (Match Case unchecked) matches product name or description case-insensitively.<br>Bullet 2: When Match Case (Aa) is checked (case_sensitive=true), search enforces exact letter casing.<br>Bullet 3: Unmatched search queries render 0 products with an empty-state message ('No products match your search or filters'). |
| **FR-7** | Product Catalog | Category, Price & Stock Filters | Bullet 1: Category pills, Min/Max price inputs, In stock only toggle, and search query combine using logical AND.<br>Bullet 2: Price range filters return only products with min_price <= price <= max_price.<br>Bullet 3: Negative prices or inverted ranges (min_price > max_price) return HTTP 400 with an inline validation error. |
| **FR-8** | Product Catalog | Deterministic Sorting | Bullet 1: Supports deterministic ordering by Featured (ID ASC), Price: Low to High, Price: High to Low, and Name: A to Z. |
| **FR-9** | Shopping Cart | Add Item to Cart & Stock Enforcement | Bullet 1: Adding integer quantity >= 1 of an in-stock item creates or increments the cart line item.<br>Bullet 2: Quantities <= 0 (zero or negative) and out-of-stock items (stock == 0) are rejected with HTTP 400.<br>Bullet 3: Resulting cumulative quantity in cart (existing_qty + added_qty) must not exceed product.stock (HTTP 400 if exceeded). |
| **FR-10** | Shopping Cart | Update Cart Item Quantity | Bullet 1: Updating line item quantity within 1..product.stock persists to SQLite and recalculates line total and subtotal.<br>Bullet 2: Updating quantity to <= 0 or > product.stock is rejected with HTTP 400. |
| **FR-11** | Shopping Cart | Remove Item & Clear Cart | Bullet 1: Removing an individual item deletes that line item and recalculates cart totals.<br>Bullet 2: Clear Cart removes all items and clears any active promo code. |
| **FR-12** | Shopping Cart | Cart Persistence & Exact Calculation | Bullet 1: Cart contents persist in SQLite across browser refreshes and logout/login cycles.<br>Bullet 2: Line totals, subtotal, discount, and grand total (Subtotal - Discount) are computed in exact integer cents. |
| **FR-13** | Promo Engine | Apply Promo Code | Bullet 1: Applying a valid active promo code (e.g., SAVE10 for 10% off) persists on the cart and deducts the rounded cent discount. |
| **FR-14** | Promo Engine | Promo Code Validation Rules | Bullet 1: Rejects promo application on an empty cart (400), expired codes such as EXPIRED20 (400), and unknown codes (404).<br>Bullet 2: Trims leading/trailing whitespace and matches promo codes case-insensitively before lookup. |
| **FR-15** | Promo Engine | Remove Promo & Automatic Recalculation | Bullet 1: Adding, updating, or removing cart items automatically recalculates the active promo discount against the new subtotal.<br>Bullet 2: Removing the promo manually or removing the last item from the cart resets discount to $0.00. |
| **FR-16** | Checkout & Orders | Shipping & Payment Form Validation | Bullet 1: Full Name (2-80 chars), Street Address (5-200 chars), City (2-60 chars), and Postal Code (4-10 alphanumeric chars) are required.<br>Bullet 2: Phone must contain 10 to 15 numeric digits after stripping spaces/hyphens/parentheses.<br>Bullet 3: Card Number must contain exactly 16 numeric digits; CVV must contain 3 or 4 numeric digits.<br>Bullet 4: Card Expiry must match MM/YY (months 01-12) and must not be prior to the current month/year. |
| **FR-17** | Checkout & Orders | Atomic Stock Verification & Deduction | Bullet 1: Rejects checkout on an empty cart (400) and returns HTTP 409 Conflict (rolling back) if any item exceeds current stock.<br>Bullet 2: On valid checkout, atomically deducts ordered quantities from product stock, saves order + items, and clears cart and promo. |
| **FR-18** | Checkout & Orders | Order Confirmation Screen | Bullet 1: Displays unique order number (GS-YYYY-NNNN), timestamp, masked card (last 4 digits only), shipping address, items, discount, and total. |
| **FR-19** | Checkout & Orders | Post-Order Stock Reflection & Order History | Bullet 1: Returning to catalog immediately shows updated decremented stock counts (switching to Out of Stock if 0).<br>Bullet 2: Order History displays the signed-in user's completed orders newest-first. |

---

## 2. Module 1 — Authentication (`TC-01` – `TC-08`)

| Field | Details |
| :--- | :--- |
| **Name** | **TC-01: Verify successful user registration with valid name, email, and password** |
| **Requirement** | FR-1 (User Registration), bullets 1, 2, 3, and 4 |
| **Preconditions** | Storefront is open at http://127.0.0.1:8000 in base state BS-1 (Logged-Out Guest). |
| **Test Data** | Full Name: Jamie QA | Email: jamie.qa@example.com | Password: Secure123 |
| **Steps** | 1. Click the 'Create account' button in the top navigation bar.<br>2. Verify the authentication dialog opens on the 'Create account' tab.<br>3. Enter 'Jamie QA' into the Full Name field.<br>4. Enter 'jamie.qa@example.com' into the Email field.<br>5. Enter 'Secure123' into the Password field.<br>6. Click the 'Create account' submit button. |
| **Expected results** | 1. POST /api/auth/signup returns HTTP 201 Created and sets the HttpOnly gs_session cookie.<br>2. The dialog closes, a welcome toast appears, and the header displays 'Signed in as Jamie QA' with a 'Sign out' button.<br>3. Return to base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-02: Verify signup rejects invalid email format** |
| **Requirement** | FR-1 (User Registration), bullet 2 |
| **Preconditions** | Storefront is open at http://127.0.0.1:8000 in base state BS-1 (Logged-Out Guest). |
| **Test Data** | Full Name: Jamie QA | Email: invalid-email-format | Password: Password123 |
| **Steps** | 1. Click the 'Create account' button in the header.<br>2. Enter 'Jamie QA' in Full Name.<br>3. Enter 'invalid-email-format' in Email.<br>4. Enter 'Password123' in Password.<br>5. Click 'Create account'. |
| **Expected results** | 1. POST /api/auth/signup returns HTTP 422 Unprocessable Content.<br>2. The Email input is highlighted invalid and displays inline error 'Please enter a valid email address.'<br>3. User remains in logged-out guest state (BS-1). |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-03: Verify signup rejects password shorter than 8 characters (7-char boundary)** |
| **Requirement** | FR-1 (User Registration), bullet 3 |
| **Preconditions** | Storefront is open at http://127.0.0.1:8000 in base state BS-1 (Logged-Out Guest). |
| **Test Data** | Full Name: Jamie QA | Email: boundary@example.com | Password: Pass123 (7 characters) |
| **Steps** | 1. Click 'Create account' in the header.<br>2. Enter 'Jamie QA' in Full Name and 'boundary@example.com' in Email.<br>3. Enter 'Pass123' (7 characters — 1 below minimum boundary 8) in Password.<br>4. Click 'Create account'. |
| **Expected results** | 1. POST /api/auth/signup returns HTTP 422.<br>2. Password field shows inline error 'Password must be between 8 and 64 characters.'<br>3. Account is not created; remain in base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-04: Verify signup rejects password missing a numeric digit** |
| **Requirement** | FR-1 (User Registration), bullet 3 |
| **Preconditions** | Storefront is open at http://127.0.0.1:8000 in base state BS-1 (Logged-Out Guest). |
| **Test Data** | Full Name: Jamie QA | Email: nodigit@example.com | Password: OnlyLettersHere (15 letters, 0 digits) |
| **Steps** | 1. Click 'Create account' in the header.<br>2. Enter 'Jamie QA' in Full Name and 'nodigit@example.com' in Email.<br>3. Enter 'OnlyLettersHere' in Password.<br>4. Click 'Create account'. |
| **Expected results** | 1. POST /api/auth/signup returns HTTP 422.<br>2. Password field shows inline error 'Password must contain at least one letter and one number.'<br>3. Account is not created; remain in base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-05: Verify signup rejects duplicate email case-insensitively with HTTP 409** |
| **Requirement** | FR-1 (User Registration), bullet 2 |
| **Preconditions** | Storefront is open in base state BS-1; seeded user alex.tester@gadgets-store.test already exists. |
| **Test Data** | Full Name: Alex Clone | Email: ALEX.TESTER@gadgets-store.test | Password: Password123 |
| **Steps** | 1. Click 'Create account' in the header.<br>2. Enter 'Alex Clone' in Full Name.<br>3. Enter 'ALEX.TESTER@gadgets-store.test' (uppercase variant of existing email) in Email.<br>4. Enter 'Password123' in Password and click 'Create account'. |
| **Expected results** | 1. POST /api/auth/signup returns HTTP 409 Conflict.<br>2. The dialog alert banner displays 'Email is already registered.'<br>3. No duplicate user record is created; remain in base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-06: Verify valid login (case-insensitive email) and session persistence after reload** |
| **Requirement** | FR-2 (User Login), bullets 1 and 3; FR-3 (Session Persistence), bullet 1 |
| **Preconditions** | Storefront is open at http://127.0.0.1:8000 in base state BS-1 (Logged-Out Guest). |
| **Test Data** | Email: ALEX.TESTER@gadgets-store.test | Password: Password123 |
| **Steps** | 1. Click 'Sign in' in the top navigation bar.<br>2. Enter 'ALEX.TESTER@gadgets-store.test' in Email and 'Password123' in Password.<br>3. Click the 'Sign in' submit button.<br>4. After sign-in succeeds, press F5 / refresh the browser page. |
| **Expected results** | 1. POST /api/auth/login returns HTTP 200 OK and header updates to 'Signed in as Alex Tester'.<br>2. After refreshing the page, GET /api/auth/me restores the session and the header still displays 'Signed in as Alex Tester'.<br>3. Return to base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-07: Verify login rejects wrong password and unknown email with generic error** |
| **Requirement** | FR-2 (User Login), bullet 2 |
| **Preconditions** | Storefront is open at http://127.0.0.1:8000 in base state BS-1 (Logged-Out Guest). |
| **Test Data** | Attempt 1: alex.tester@gadgets-store.test / WrongPass99 | Attempt 2: ghost@gadgets-store.test / Password123 |
| **Steps** | 1. Click 'Sign in' in the header.<br>2. Enter 'alex.tester@gadgets-store.test' and 'WrongPass99', then click 'Sign in'.<br>3. Record the error message displayed.<br>4. Replace Email with 'ghost@gadgets-store.test' and Password with 'Password123', then click 'Sign in'. |
| **Expected results** | 1. Both attempts return HTTP 401 Unauthorized.<br>2. Both attempts display the exact same generic error 'Invalid email or password.' without revealing whether the email exists.<br>3. Remain in base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-08: Verify logout invalidates session and guest guard blocks cart/order access** |
| **Requirement** | FR-3 (Logout), bullet 2; FR-4 (Protected Resource Guard), bullets 1 and 2 |
| **Preconditions** | Signed in as Alex Tester in base state BS-2 (Logged-In Empty Cart). |
| **Test Data** | Action: Click Sign out, reload page, then click Add to Cart on Product 1 and inspect GET /api/cart. |
| **Steps** | 1. Click 'Sign out' in the header.<br>2. Refresh the browser page to confirm session does not persist.<br>3. Click 'Add to Cart' on ProNoise ANC Headphones while signed out.<br>4. Send an unauthenticated GET request to /api/cart (via Swagger /docs or DevTools). |
| **Expected results** | 1. POST /api/auth/logout clears the session cookie and header reverts to 'Sign in' and 'Create account'.<br>2. Clicking 'Add to Cart' as a guest displays toast 'Please sign in to add items to your cart.' and opens the Sign In dialog.<br>3. GET /api/cart without a session cookie returns HTTP 401 Unauthorized. Return to base state BS-2. |


---

## 3. Module 2 — Product Catalog, Search & Filter (`TC-09` – `TC-17`)

| Field | Details |
| :--- | :--- |
| **Name** | **TC-09: Verify catalog renders all 10 products with accurate prices, images, and stock badges** |
| **Requirement** | FR-5 (Product Catalog Display), bullets 1 and 2 |
| **Preconditions** | Storefront is open at http://127.0.0.1:8000 in base state BS-1 (Logged-Out Guest). |
| **Test Data** | Expected catalog count: 10 products (e.g., ProNoise ANC Headphones $149.99 In Stock (8), GlidePro Mouse $64.99 Low Stock (3), Keyboard $129.99 Out of Stock). |
| **Steps** | 1. Load http://127.0.0.1:8000 and scroll to the 'Trending Hardware' product grid.<br>2. Verify the product count indicator and inspect all rendered cards.<br>3. Inspect stock badges across stock levels 8, 3, 2, 1, and 0.<br>4. Verify all product images render cleanly without broken image placeholders. |
| **Expected results** | 1. Counter reads '10 products shown' and all 10 product cards display formatted prices and loaded studio photos.<br>2. Badges show green 'In Stock (N)' for stock >= 4, soft-red 'Low Stock (N)' for stock 1-3, and grey 'Out of Stock' for stock == 0.<br>3. Remain in base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-10: Verify out-of-stock product (stock = 0) disables Add-to-Cart control** |
| **Requirement** | FR-5 (Product Catalog Display), bullets 2 and 3 |
| **Preconditions** | Signed in as Alex Tester in base state BS-5 (Quantum Mechanical Keyboard has stock = 0). |
| **Test Data** | Target Product: Quantum Mechanical Keyboard (ID 5, SKU GS-PER-01, stock = 0). |
| **Steps** | 1. Locate the 'Quantum Mechanical Keyboard' card in the catalog.<br>2. Inspect its stock badge, quantity input, and action button.<br>3. Attempt to click the button on the card. |
| **Expected results** | 1. The card badge displays 'Out of Stock'.<br>2. Both the quantity input and the button (labeled 'Out of Stock') are disabled and cannot be clicked.<br>3. Cart count remains 0. Return to base state BS-5. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-11: Verify default case-insensitive search ('anc') matches uppercase 'ANC'** |
| **Requirement** | FR-6 (Product Search & Case-Sensitivity Toggle), bullet 1 |
| **Preconditions** | Storefront is open in base state BS-1 with Match Case (Aa) unchecked. |
| **Test Data** | Search query: anc | Match Case (Aa): Unchecked |
| **Steps** | 1. Click in the 'Search here' input field.<br>2. Enter 'anc'.<br>3. Verify the 'Match Case (Aa)' checkbox is unchecked.<br>4. Click 'Apply'. |
| **Expected results** | 1. Catalog updates to '1 product shown' displaying 'ProNoise ANC Headphones' ($149.99).<br>2. Click 'Reset' to restore all 10 products and return to base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-12: Verify case-sensitive search (Match Case checked) distinguishes 'anc' vs 'ANC'** |
| **Requirement** | FR-6 (Product Search & Case-Sensitivity Toggle), bullets 2 and 3 |
| **Preconditions** | Storefront is open in base state BS-1 (10 products visible, filters cleared). |
| **Test Data** | Query 1: anc (Match Case: Checked) | Query 2: ANC (Match Case: Checked) |
| **Steps** | 1. Enter 'anc' in the 'Search here' field.<br>2. Check the 'Match Case (Aa)' checkbox and click 'Apply'.<br>3. Observe the catalog output.<br>4. Replace the search text with 'ANC' (keeping Match Case checked) and click 'Apply'. |
| **Expected results** | 1. Query 'anc' with Match Case checked shows '0 products shown' and 'No products match your search or filters'.<br>2. Query 'ANC' with Match Case checked shows '1 product shown': 'ProNoise ANC Headphones'.<br>3. Click 'Reset' to return to base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-13: Verify unmatched search query displays clear empty-state message** |
| **Requirement** | FR-6 (Product Search & Case-Sensitivity Toggle), bullet 3 |
| **Preconditions** | Storefront is open in base state BS-1. |
| **Test Data** | Search query: NonExistentGadgetXYZ |
| **Steps** | 1. Enter 'NonExistentGadgetXYZ' in the 'Search here' field.<br>2. Click 'Apply'.<br>3. Click 'Clear all filters' inside the empty-state panel. |
| **Expected results** | 1. Catalog displays '0 products shown' and empty-state heading 'No products match your search or filters'.<br>2. Clicking 'Clear all filters' restores all 10 products and returns to base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-14: Verify category filter pill and In stock only toggle combine using logical AND** |
| **Requirement** | FR-7 (Category, Price & Stock Filters), bullet 1 |
| **Preconditions** | Storefront is open in base state BS-1 (Peripherals has 2 items: Keyboard stock=0 and Mouse stock=3). |
| **Test Data** | Category: PERIPHERALS | In stock only: Checked |
| **Steps** | 1. Click the 'PERIPHERALS' category pill.<br>2. Observe the count of displayed products (should be 2).<br>3. Check the 'In stock only' checkbox. |
| **Expected results** | 1. Selecting PERIPHERALS initially shows 2 products (Quantum Mechanical Keyboard and GlidePro Wireless Mouse).<br>2. Checking 'In stock only' filters to '1 product shown': GlidePro Wireless Mouse ($64.99, Low Stock (3)).<br>3. Click 'Reset' to return to base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-15: Verify valid price range filter ($20 - $60) returns only products within bounds** |
| **Requirement** | FR-7 (Category, Price & Stock Filters), bullet 2 |
| **Preconditions** | Storefront is open in base state BS-1. |
| **Test Data** | Min $: 20 | Max $: 60 |
| **Steps** | 1. Enter '20' into the Min $ input.<br>2. Enter '60' into the Max $ input.<br>3. Click 'Apply'. |
| **Expected results** | 1. Only 3 products within $20.00-$60.00 appear: PulseBand Fitness Tracker ($49.99), MagCharge 3-in-1 Dock ($59.99), and HyperLink USB-C 7-in-1 Hub ($34.99).<br>2. LumiGlow RGB Smart Bulb ($19.99) and GlidePro Wireless Mouse ($64.99) are excluded.<br>3. Click 'Reset' to return to base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-16: Verify invalid price filters (min > max and negative price) show validation error** |
| **Requirement** | FR-7 (Category, Price & Stock Filters), bullet 3 |
| **Preconditions** | Storefront is open in base state BS-1. |
| **Test Data** | Case A: Min $ = 200, Max $ = 50 | Case B: Min $ = -10, Max $ = (blank) |
| **Steps** | 1. Enter '200' in Min $ and '50' in Max $, then click 'Apply'.<br>2. Observe the inline filter error message.<br>3. Replace Min $ with '-10' and clear Max $, then click 'Apply'. |
| **Expected results** | 1. Case A returns HTTP 400 and shows inline error 'Minimum price cannot exceed maximum price.'<br>2. Case B returns HTTP 400 and shows inline error 'Minimum price cannot be negative.'<br>3. Click 'Reset' to return to base state BS-1. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-17: Verify deterministic sorting (Price Low-High, Price High-Low, Name A-Z)** |
| **Requirement** | FR-8 (Deterministic Sorting), bullet 1 |
| **Preconditions** | Storefront is open in base state BS-1. |
| **Test Data** | Sort options: price_asc, price_desc, name_asc |
| **Steps** | 1. Select 'Price: Low to High' from the Sort dropdown and verify first & last cards.<br>2. Select 'Price: High to Low' and verify first & last cards.<br>3. Select 'Name: A to Z' and verify alphabetical ordering. |
| **Expected results** | 1. Price: Low to High starts with LumiGlow RGB Smart Bulb ($19.99) and ends with NanoDash 4K Action Cam ($299.99).<br>2. Price: High to Low starts with NanoDash 4K Action Cam ($299.99) and ends with LumiGlow RGB Smart Bulb ($19.99).<br>3. Name: A to Z begins with ChronoFit OLED Smartwatch and ends with Quantum Mechanical Keyboard. Click 'Reset' to return to BS-1. |


---

## 4. Module 3 — Shopping Cart (`TC-18` – `TC-25`)

| Field | Details |
| :--- | :--- |
| **Name** | **TC-18: Verify adding 1 in-stock item updates cart badge, drawer, and subtotal** |
| **Requirement** | FR-9 (Add Item to Cart), bullet 1; FR-12 (Cart Calculation), bullet 2 |
| **Preconditions** | Signed in as Alex Tester in base state BS-2 (Logged-In Empty Cart). |
| **Test Data** | Product: ProNoise ANC Headphones (ID 1, $149.99, stock 8) | Quantity: 1 |
| **Steps** | 1. Locate ProNoise ANC Headphones and verify its quantity box shows '1'.<br>2. Click 'Add to Cart'.<br>3. Click the 'Cart' button in the header to open the Cart Drawer. |
| **Expected results** | 1. Header cart badge updates from 0 to 1 and toast 'Added to cart.' appears.<br>2. Cart Drawer lists 1x ProNoise ANC Headphones with Line Total $149.99, Subtotal $149.99, Shipping Free, and Total $149.99.<br>3. Return to base state BS-2. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-19: Verify adding quantity 0 is rejected with validation error** |
| **Requirement** | FR-9 (Add Item to Cart), bullet 2 |
| **Preconditions** | Signed in as Alex Tester in base state BS-2 (Logged-In Empty Cart). |
| **Test Data** | Product: ProNoise ANC Headphones (ID 1) | Quantity: 0 |
| **Steps** | 1. Change the quantity input on ProNoise ANC Headphones to '0'.<br>2. Click 'Add to Cart'. |
| **Expected results** | 1. POST /api/cart/items returns HTTP 400 Bad Request.<br>2. Error toast displays 'Quantity must be at least 1.' and cart badge remains 0.<br>3. Remain in base state BS-2. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-20: Verify adding negative quantity (-2) is rejected** |
| **Requirement** | FR-9 (Add Item to Cart), bullet 2 |
| **Preconditions** | Signed in as Alex Tester in base state BS-2 (Logged-In Empty Cart). |
| **Test Data** | Product: ProNoise ANC Headphones (ID 1) | Quantity: -2 |
| **Steps** | 1. Change the quantity input on ProNoise ANC Headphones to '-2'.<br>2. Click 'Add to Cart'. |
| **Expected results** | 1. POST /api/cart/items returns HTTP 400 Bad Request.<br>2. Error toast displays 'Quantity must be at least 1.' and cart remains empty (badge 0).<br>3. Remain in base state BS-2. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-21: Verify adding an out-of-stock product (id = 5, stock = 0) is rejected** |
| **Requirement** | FR-9 (Add Item to Cart), bullet 2 |
| **Preconditions** | Signed in as Alex Tester in base state BS-5 (Quantum Mechanical Keyboard ID 5 has stock = 0). |
| **Test Data** | API Payload: POST /api/cart/items with {"product_id": 5, "quantity": 1} |
| **Steps** | 1. Verify the UI button for Quantum Mechanical Keyboard is disabled.<br>2. While authenticated, send POST /api/cart/items with {"product_id": 5, "quantity": 1} via Swagger (/docs) or DevTools. |
| **Expected results** | 1. Backend rejects the request with HTTP 400 Bad Request and detail 'Product is out of stock.'<br>2. Cart remains empty (0 items). Return to base state BS-5. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-22: Verify single add request exceeding available stock (qty = 3, stock = 2) is rejected** |
| **Requirement** | FR-9 (Add Item to Cart), bullet 3 |
| **Preconditions** | Signed in as Alex Tester in base state BS-2 (MagCharge 3-in-1 Dock has stock = 2). |
| **Test Data** | Product: MagCharge 3-in-1 Dock (ID 7, stock = 2) | Quantity: 3 |
| **Steps** | 1. Locate MagCharge 3-in-1 Dock (Low Stock (2)).<br>2. Enter '3' into its quantity input and click 'Add to Cart'. |
| **Expected results** | 1. POST /api/cart/items returns HTTP 400 Bad Request.<br>2. Error toast displays 'Requested quantity exceeds available stock (2 available).' and cart badge stays 0.<br>3. Remain in base state BS-2. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-23: Verify cart quantity update recalculates subtotal and rejects 0 or > stock** |
| **Requirement** | FR-10 (Update Cart Quantity), bullets 1 and 2; FR-12, bullet 2 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3 (1x ProNoise ANC Headphones, $149.99, stock 8). |
| **Test Data** | Valid update: qty = 2 | Invalid updates: qty = 0 and qty = 9 (exceeds stock 8) |
| **Steps** | 1. Open the Cart Drawer.<br>2. Click '+' to increment ProNoise ANC Headphones quantity from 1 to 2.<br>3. Type '0' into the cart quantity input and press Enter/blur.<br>4. Type '9' into the cart quantity input and press Enter/blur. |
| **Expected results** | 1. Incrementing to 2 updates Line Total, Subtotal, and Total to $299.98 (cart badge = 2).<br>2. Entering 0 is rejected (HTTP 400: 'Quantity must be at least 1. Use remove to delete an item.').<br>3. Entering 9 is rejected (HTTP 400: 'Requested quantity exceeds available stock (8 available).'). Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-24: Verify repeated Add-to-Cart cannot exceed cumulative available stock (2 + 1 > 2)** |
| **Requirement** | FR-9 (Add Item to Cart), bullet 3 |
| **Preconditions** | Signed in as Alex Tester in base state BS-4 (Cart already holds 2x MagCharge 3-in-1 Dock, where available stock = 2). |
| **Test Data** | Product: MagCharge 3-in-1 Dock (ID 7, stock = 2, existing cart qty = 2) | Additional Add qty: 1 |
| **Steps** | 1. Verify cart badge shows 2 (2x MagCharge 3-in-1 Dock already in cart).<br>2. In the catalog grid, locate MagCharge 3-in-1 Dock (Low Stock (2)) with quantity input set to '1'.<br>3. Click 'Add to Cart'.<br>4. Open the Cart Drawer and inspect the quantity of MagCharge 3-in-1 Dock. |
| **Expected results** | 1. POST /api/cart/items rejects the cumulative add with HTTP 400 ('Requested quantity exceeds available stock').<br>2. Cart quantity for MagCharge 3-in-1 Dock remains capped at 2 (never reaches 3).<br>3. Return to base state BS-4. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-25: Verify removing an item, clearing cart, and cart persistence across reload/re-login** |
| **Requirement** | FR-11 (Remove & Clear Cart), bullets 1 and 2; FR-12 (Persistence), bullet 1 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3 (1x ProNoise ANC Headphones in cart). |
| **Test Data** | Add 1x PulseBuds Mini Earbuds ($79.50), reload, remove PulseBuds, then Clear Cart. |
| **Steps** | 1. Add 1x PulseBuds Mini Earbuds from the catalog (cart badge becomes 2).<br>2. Refresh the browser page and verify cart badge still displays 2.<br>3. Open the Cart Drawer and click 'Remove' on PulseBuds Mini Earbuds.<br>4. Click 'Clear Cart' at the bottom of the Cart Drawer. |
| **Expected results** | 1. Cart persists across reload showing both items ($229.49 subtotal).<br>2. Removing PulseBuds leaves 1x ProNoise ANC Headphones ($149.99 subtotal).<br>3. Clicking 'Clear Cart' empties all items, shows 'Your cart is empty', and resets badge to 0. Return to base state BS-3. |


---

## 5. Module 4 — Promo Code Engine (`TC-26` – `TC-31`)

| Field | Details |
| :--- | :--- |
| **Name** | **TC-26: Verify applying valid promo code SAVE10 deducts 10% (-$15.00 on $149.99)** |
| **Requirement** | FR-13 (Apply Promo Code), bullet 1 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3 (1x ProNoise ANC Headphones, $149.99, no promo applied). |
| **Test Data** | Promo Code: SAVE10 |
| **Steps** | 1. Click 'Cart' in the header to open the Cart Drawer.<br>2. Enter 'SAVE10' into the Promo Code input.<br>3. Click 'Apply'. |
| **Expected results** | 1. POST /api/cart/promo returns HTTP 200 OK and feedback shows 'Applied SAVE10 (10% off your entire order).'<br>2. Discount row appears with badge 'SAVE10' and amount '-$15.00' (10% of $149.99 rounded half-up).<br>3. Grand Total updates from $149.99 to $134.99. Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-27: Verify applying expired promo code EXPIRED20 is rejected as expired** |
| **Requirement** | FR-14 (Promo Code Validation Rules), bullet 1 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3 (1x ProNoise ANC Headphones in cart). |
| **Test Data** | Promo Code: EXPIRED20 (expires_at = 2025-12-31) |
| **Steps** | 1. Open the Cart Drawer.<br>2. Enter 'EXPIRED20' into the Promo Code input.<br>3. Click 'Apply'. |
| **Expected results** | 1. POST /api/cart/promo returns HTTP 400 Bad Request.<br>2. Inline promo feedback displays error 'Promo code has expired.'<br>3. Discount remains hidden ($0.00) and Total stays $149.99. Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-28: Verify unknown code (FAKE99) and promo application on empty cart are rejected** |
| **Requirement** | FR-14 (Promo Code Validation Rules), bullet 1 |
| **Preconditions** | Part A starts in BS-3 (1 item in cart); Part B starts in BS-2 (empty cart). |
| **Test Data** | Part A (BS-3): FAKE99 | Part B (BS-2): SAVE10 on empty cart |
| **Steps** | 1. In BS-3, open the Cart Drawer, enter 'FAKE99', and click 'Apply'.<br>2. Reset to BS-2 (empty cart), open the Cart Drawer, enter 'SAVE10', and click 'Apply'. |
| **Expected results** | 1. Part A returns HTTP 404 and displays 'Promo code not found.' (Total remains $149.99).<br>2. Part B returns HTTP 400 and displays 'Cannot apply promo code to an empty cart.'<br>3. Return to base state BS-2. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-29: Verify promo code input trims whitespace and matches case-insensitively** |
| **Requirement** | FR-14 (Promo Code Validation Rules), bullet 2 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3 (1x ProNoise ANC Headphones, $149.99, no promo). |
| **Test Data** | Input 1: save10 (lowercase) | Input 2: ' SAVE10 ' (leading and trailing space) |
| **Steps** | 1. Open the Cart Drawer.<br>2. Enter 'save10' in the Promo Code field and click 'Apply'.<br>3. If applied, click 'Remove' to clear the promo.<br>4. Enter ' SAVE10 ' (with leading and trailing space) and click 'Apply'. |
| **Expected results** | 1. Both 'save10' and ' SAVE10 ' are normalized to 'SAVE10' and accepted (HTTP 200 OK).<br>2. Cart applies badge 'SAVE10', Discount '-$15.00', and Grand Total '$134.99'.<br>3. Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-30: Verify updating cart item quantity dynamically recalculates active promo discount** |
| **Requirement** | FR-15 (Remove Promo & Automatic Recalculation), bullet 1 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3 (1x ProNoise ANC Headphones, $149.99). |
| **Test Data** | Promo: SAVE10 | Quantity change: 1 -> 2 |
| **Steps** | 1. Open the Cart Drawer, apply 'SAVE10' (verify Discount -$15.00, Total $134.99).<br>2. Click '+' on ProNoise ANC Headphones to increase quantity from 1 to 2. |
| **Expected results** | 1. Subtotal updates to $299.98.<br>2. Active SAVE10 discount automatically recalculates from -$15.00 to -$30.00.<br>3. Grand Total updates to $269.98. Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-31: Verify removing promo code and removing last cart item reset discount to $0.00** |
| **Requirement** | FR-15 (Remove Promo & Automatic Recalculation), bullet 2 |
| **Preconditions** | Signed in as Alex Tester in base state BS-4 (2x MagCharge 3-in-1 Dock, $119.98, SAVE10 active -> -$12.00, Total $107.98). |
| **Test Data** | Action 1: Click Remove next to SAVE10 | Action 2: Re-apply SAVE10 then click Remove on the item |
| **Steps** | 1. Open the Cart Drawer and click 'Remove' next to the SAVE10 badge.<br>2. Verify Discount row hides and Total reverts to $119.98.<br>3. Re-apply 'SAVE10', then click 'Remove' on MagCharge 3-in-1 Dock (last item in cart). |
| **Expected results** | 1. Manual promo removal resets discount to $0.00 and Total to $119.98.<br>2. Removing the last item empties the cart and automatically clears the active SAVE10 promo (Total $0.00).<br>3. Return to base state BS-4. |


---

## 6. Module 5 — Checkout & Order Confirmation (`TC-32` – `TC-40`)

| Field | Details |
| :--- | :--- |
| **Name** | **TC-32: Verify checkout rejects missing or too-short required shipping fields** |
| **Requirement** | FR-16 (Shipping & Payment Form Validation), bullet 1 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3; navigated to Checkout view. |
| **Test Data** | Full Name: A | Street Address: 123 | City: X | Postal Code: 12 | Valid phone/card fields |
| **Steps** | 1. Open Cart Drawer and click 'Proceed to Checkout'.<br>2. Enter too-short values: Full Name 'A', Street Address '123', City 'X', Postal Code '12'.<br>3. Enter valid Phone '512-555-0199', Card '4242 4242 4242 4242', Expiry '12/28', CVV '123'.<br>4. Click 'Place Order'. |
| **Expected results** | 1. POST /api/orders returns HTTP 422 with field-level errors on full_name, shipping_address, city, and postal_code.<br>2. No order is created and ProNoise ANC Headphones stock remains 8.<br>3. Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-33: Verify phone validation boundaries (rejects 9 & 16 digits; accepts 10-15 digits)** |
| **Requirement** | FR-16 (Shipping & Payment Form Validation), bullet 2 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3; on Checkout view with all other fields valid. |
| **Test Data** | Invalid: 123456789 (9 digits) & 1234567890123456 (16 digits) | Valid: 512-555-0199 (10 digits) |
| **Steps** | 1. Fill valid shipping/card fields, enter '123456789' (9 digits) in Phone, and click 'Place Order'.<br>2. Replace Phone with '1234567890123456' (16 digits) and click 'Place Order'.<br>3. Replace Phone with '512-555-0199' (10 digits) and click 'Place Order'. |
| **Expected results** | 1. Both 9-digit and 16-digit inputs return HTTP 422 with inline error 'Phone number must contain 10 to 15 digits.'<br>2. 10-digit formatted input '512-555-0199' is accepted and order succeeds (HTTP 201).<br>3. Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-34: Verify card number length validation (rejects 15 & 17 digits; accepts 16 digits)** |
| **Requirement** | FR-16 (Shipping & Payment Form Validation), bullet 3 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3; on Checkout view with all other fields valid. |
| **Test Data** | Invalid: 424242424242424 (15 digits) & 42424242424242421 (17 digits) | Valid: 4242 4242 4242 4242 |
| **Steps** | 1. Fill valid shipping/phone/expiry/CVV fields, enter 15-digit card number, and click 'Place Order'.<br>2. Replace Card Number with 17-digit number and click 'Place Order'.<br>3. Replace Card Number with '4242 4242 4242 4242' (16 digits) and click 'Place Order'. |
| **Expected results** | 1. Both 15-digit and 17-digit inputs return HTTP 422 with inline error 'Card number must be exactly 16 digits.'<br>2. 16-digit formatted card succeeds (HTTP 201) and receipt displays only masked last 4 digits ('•••• •••• •••• 4242').<br>3. Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-35: Verify CVV validation (rejects 2 & 5 digits; accepts 3 or 4 digits)** |
| **Requirement** | FR-16 (Shipping & Payment Form Validation), bullet 3 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3; on Checkout view with all other fields valid. |
| **Test Data** | Invalid: 12 (2 digits) & 12345 (5 digits) | Valid: 1234 (4 digits) |
| **Steps** | 1. Fill valid shipping/card/expiry fields, enter '12' in CVV, and click 'Place Order'.<br>2. Replace CVV with '12345' and click 'Place Order'.<br>3. Replace CVV with '1234' and click 'Place Order'. |
| **Expected results** | 1. Both 2-digit and 5-digit CVVs return HTTP 422 with inline error 'CVV must be 3 or 4 digits.'<br>2. 4-digit CVV '1234' passes validation and creates the order (HTTP 201).<br>3. Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-36: Verify card expiry syntax rejects invalid month (13/28) and bad format (1228)** |
| **Requirement** | FR-16 (Shipping & Payment Form Validation), bullet 4 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3; on Checkout view with all other fields valid. |
| **Test Data** | Invalid 1: 13/28 (month 13) | Invalid 2: 1228 (missing slash) |
| **Steps** | 1. Fill valid shipping/card/CVV fields, enter '13/28' in Expiry Date, and click 'Place Order'.<br>2. Replace Expiry Date with '1228' and click 'Place Order'. |
| **Expected results** | 1. Both inputs return HTTP 422 with inline error 'Expiry date must be in MM/YY format.'<br>2. No order is created and product stock remains 8. Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-37: Verify checkout rejects expired past card expiry date (01/20) without deducting stock** |
| **Requirement** | FR-16 (Shipping & Payment Form Validation), bullet 4 |
| **Preconditions** | Signed in as Alex Tester in base state BS-3 (1x ProNoise ANC Headphones, stock 8); on Checkout view. |
| **Test Data** | Valid shipping + Card: 4242 4242 4242 4242 | Expiry Date: 01/20 (past date) | CVV: 123 |
| **Steps** | 1. Open Checkout from BS-3 and fill valid Full Name, Address, City, Postal Code, Phone, Card Number, and CVV.<br>2. Enter '01/20' (expired past date) into the Expiry Date field.<br>3. Click 'Place Order'. |
| **Expected results** | 1. POST /api/orders returns HTTP 422 with inline error 'Card has expired. Please use a valid future expiry date.'<br>2. No order is created and ProNoise ANC Headphones stock remains 8.<br>3. Return to base state BS-3. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-38: Verify checkout rejects empty cart and returns HTTP 409 when cart exceeds stock** |
| **Requirement** | FR-17 (Atomic Stock Verification & Deduction), bullet 1 |
| **Preconditions** | Part A starts in BS-2 (empty cart); Part B verifies atomic stock guard on checkout. |
| **Test Data** | Part A: POST /api/orders with valid payload on empty cart (BS-2) | Part B: Cart qty exceeding available stock |
| **Steps** | 1. In BS-2 (empty cart), verify 'Proceed to Checkout' is disabled in Cart Drawer.<br>2. Send POST /api/orders with valid checkout JSON while cart is empty.<br>3. Verify that if a cart line exceeds current stock at checkout time, POST /api/orders rolls back atomically. |
| **Expected results** | 1. Empty-cart checkout returns HTTP 400 ('Cannot checkout with an empty cart.').<br>2. Insufficient-stock checkout returns HTTP 409 Conflict without deducting stock or clearing cart.<br>3. Return to base state BS-2. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-39: Verify valid checkout deducts stock (2 -> 0), clears cart/promo, masks card, shows receipt** |
| **Requirement** | FR-17, bullet 2; FR-18 (Order Confirmation Screen), bullet 1 |
| **Preconditions** | Signed in as Alex Tester in base state BS-4 (2x MagCharge 3-in-1 Dock, stock 2, SAVE10 active -> Total $107.98). |
| **Test Data** | Address: 420 Circuit Ave, Suite 4B | City: Austin | Postal: 78701 | Phone: 512-555-0199 | Card: 4242 4242 4242 4242 | Expiry: 12/28 | CVV: 123 |
| **Steps** | 1. Open Cart Drawer and click 'Proceed to Checkout'.<br>2. Verify Order Summary shows Subtotal $119.98, Discount SAVE10 -$12.00, Shipping Free, Total $107.98.<br>3. Fill all shipping and payment fields with the valid test data above.<br>4. Click 'Place Order · $107.98'. |
| **Expected results** | 1. POST /api/orders returns HTTP 201 Created and transitions to the Order Confirmation screen.<br>2. Receipt shows Order Number (GS-2026-0001), masked card '•••• •••• •••• 4242', Promo 'SAVE10', Subtotal $119.98, Discount -$12.00, and Total Paid $107.98.<br>3. Header cart badge resets to 0 and MagCharge 3-in-1 Dock stock is deducted from 2 to 0. Return to base state BS-4. |

| Field | Details |
| :--- | :--- |
| **Name** | **TC-40: Verify post-checkout catalog reflects decremented stock and Order History lists order** |
| **Requirement** | FR-19 (Post-Order Stock Reflection & Order History), bullets 1 and 2 |
| **Preconditions** | Signed in as Alex Tester in base state BS-6 (1 completed order GS-2026-0001 for 1x ProNoise ANC Headphones; stock decremented 8 -> 7). |
| **Test Data** | Expected stock on ProNoise ANC Headphones: In Stock (7) | Expected Order History record: GS-2026-0001 ($149.99, Confirmed) |
| **Steps** | 1. On the Catalog view, inspect the stock badge for ProNoise ANC Headphones.<br>2. Click 'Orders' in the top navigation bar.<br>3. Inspect the rendered Order History card. |
| **Expected results** | 1. Catalog shows ProNoise ANC Headphones with updated badge 'In Stock (7)' (down from initial 8).<br>2. Order History displays order GS-2026-0001 with status 'Confirmed', item 'ProNoise ANC Headphones x 1', Total '$149.99', and masked card '•••• •••• •••• 4242'.<br>3. Return to base state BS-6. |
