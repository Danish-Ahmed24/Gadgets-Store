"""Configurable Build v1.0 edge-case defects for SQE manual testing.

Set flags to True for Build v1.0 (seeded realistic defects for Fail logs),
or False for Build v1.1 (fixed build for regression testing).
"""

from typing import Dict

# BUG-01 (FR-14): Promo code lookup omits .strip().upper() normalization.
# Entering " SAVE10 " or "save10" fails with 404 Promo code not found.
BUG_PROMO_NO_TRIM_OR_CASE_NORMALIZATION: bool = True

# BUG-02 (FR-9): Add-to-cart validates incoming quantity <= stock instead of
# (existing_cart_qty + incoming_qty) <= stock, allowing stock ceiling bypass on repeat adds.
BUG_CART_ADD_IGNORES_EXISTING_QTY_STOCK: bool = True

# BUG-03 (FR-16): Checkout card_expiry validates MM/YY regex only and omits
# checking whether the expiry month/year is already in the past (e.g., 01/20 passes).
BUG_CHECKOUT_ALLOWS_EXPIRED_CARD_DATE: bool = True


def get_bug_flags() -> Dict[str, bool]:
    return {
        "BUG-01": BUG_PROMO_NO_TRIM_OR_CASE_NORMALIZATION,
        "BUG-02": BUG_CART_ADD_IGNORES_EXISTING_QTY_STOCK,
        "BUG-03": BUG_CHECKOUT_ALLOWS_EXPIRED_CARD_DATE,
    }


def set_bug_flags(
    *,
    bug_01: bool | None = None,
    bug_02: bool | None = None,
    bug_03: bool | None = None,
) -> Dict[str, bool]:
    global BUG_PROMO_NO_TRIM_OR_CASE_NORMALIZATION
    global BUG_CART_ADD_IGNORES_EXISTING_QTY_STOCK
    global BUG_CHECKOUT_ALLOWS_EXPIRED_CARD_DATE

    if bug_01 is not None:
        BUG_PROMO_NO_TRIM_OR_CASE_NORMALIZATION = bug_01
    if bug_02 is not None:
        BUG_CART_ADD_IGNORES_EXISTING_QTY_STOCK = bug_02
    if bug_03 is not None:
        BUG_CHECKOUT_ALLOWS_EXPIRED_CARD_DATE = bug_03
    return get_bug_flags()
