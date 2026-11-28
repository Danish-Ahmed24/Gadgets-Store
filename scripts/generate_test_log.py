"""Generate Deliverable 4: Excel Test Log Report (docs/sqe/04_Test_Log_Report.xlsx) using openpyxl."""

from __future__ import annotations

import math
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from scripts.sqe_catalog_data import TEST_CASES_DATA

ROOT = Path(__file__).resolve().parent.parent
XLSX_OUT = ROOT / "docs" / "sqe" / "04_Test_Log_Report.xlsx"

# Palette matching Paperpillar / Test Plan Word docs
HEX_NAVY = "233C6B"
HEX_SUBHDR = "EEF2F9"
HEX_ZEBRA = "F7F9FC"
HEX_BORDER = "CBD5E1"
HEX_PASS_BG = "E6F4EA"
HEX_PASS_FG = "137333"
HEX_FAIL_BG = "FCE8E6"
HEX_FAIL_FG = "C5221F"
HEX_HIGH_BG = "FEE2E2"
HEX_HIGH_FG = "B91C1C"
HEX_MED_BG = "FEF3C7"
HEX_MED_FG = "92400E"

THIN_SIDE = Side(style="thin", color=HEX_BORDER)
NAVY_SIDE = Side(style="medium", color=HEX_NAVY)
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
HDR_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=NAVY_SIDE, bottom=NAVY_SIDE)

FONT_TITLE = Font(name="Calibri", size=16, bold=True, color=HEX_NAVY)
FONT_SUBTITLE = Font(name="Calibri", size=10, italic=True, color="5B6474")
FONT_SEC = Font(name="Calibri", size=12, bold=True, color=HEX_NAVY)
FONT_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FONT_BODY = Font(name="Calibri", size=9.5, color="121212")
FONT_BOLD = Font(name="Calibri", size=9.5, bold=True, color="121212")
FONT_PASS = Font(name="Calibri", size=9.5, bold=True, color=HEX_PASS_FG)
FONT_FAIL = Font(name="Calibri", size=9.5, bold=True, color=HEX_FAIL_FG)

FILL_NAVY = PatternFill("solid", fgColor=HEX_NAVY)
FILL_SUBHDR = PatternFill("solid", fgColor=HEX_SUBHDR)
FILL_ZEBRA = PatternFill("solid", fgColor=HEX_ZEBRA)
FILL_PASS = PatternFill("solid", fgColor=HEX_PASS_BG)
FILL_FAIL = PatternFill("solid", fgColor=HEX_FAIL_BG)

# Authentic Cycle 1 (Build v1.0) observed actual results for the 3 failed cases
CYCLE1_FAILURES: dict[str, str] = {
    "TC-24": (
        "FAIL (DEF-02): Clicking Add to Cart (qty 1) on MagCharge 3-in-1 Dock while 2 units were already in cart "
        "returned HTTP 200 OK instead of HTTP 400. Cart accepted quantity 3 despite only 2 units in stock."
    ),
    "TC-29": (
        "FAIL (DEF-01): Entering lowercase 'save10' and whitespace-padded ' SAVE10 ' both returned HTTP 404 "
        "with error 'Promo code not found.' instead of normalizing and applying SAVE10 (-$15.00)."
    ),
    "TC-37": (
        "FAIL (DEF-03): Submitting expired past card date '01/20' bypassed date validation, returned HTTP 201 Created, "
        "confirmed an order, and deducted ProNoise ANC Headphones stock from 8 to 7."
    ),
}

# Authentic Cycle 2 (Build v1.1) regression confirmations for the 3 remediated cases
CYCLE2_REGRESSION_ACTUALS: dict[str, str] = {
    "TC-24": (
        "PASS (DEF-02 Verified Fixed in v1.1): Repeat Add to Cart returned HTTP 400 "
        "'Requested quantity exceeds available stock (2 available; 2 already in cart).' Cart stayed capped at 2."
    ),
    "TC-29": (
        "PASS (DEF-01 Verified Fixed in v1.1): Both 'save10' and ' SAVE10 ' normalized to SAVE10 (HTTP 200 OK), "
        "applying badge SAVE10, Discount -$15.00, and Total $134.99."
    ),
    "TC-37": (
        "PASS (DEF-03 Verified Fixed in v1.1): Submitting '01/20' returned HTTP 422 with inline error "
        "'Card has expired. Please use a valid future expiry date.' No order created; stock remained 8."
    ),
}

# Concise passing actual-result narratives matching live application behavior
PASS_ACTUALS: dict[str, str] = {
    "TC-01": "HTTP 201 Created; gs_session cookie set; header updated to 'Signed in as Jamie QA' with Sign out button.",
    "TC-02": "HTTP 422; Email highlighted invalid with inline error 'Please enter a valid email address.'; user stayed guest.",
    "TC-03": "HTTP 422; Password highlighted invalid with 'Password must be between 8 and 64 characters.'; no user created.",
    "TC-04": "HTTP 422; Password displayed 'Password must contain at least one letter and one number.'; no user created.",
    "TC-05": "HTTP 409 Conflict; dialog alert displayed 'Email is already registered.'; no duplicate user inserted.",
    "TC-06": "HTTP 200 OK; signed in as Alex Tester; session persisted cleanly across browser F5 reload via /api/auth/me.",
    "TC-07": "Both wrong password and unknown email returned HTTP 401 with identical generic message 'Invalid email or password.'",
    "TC-08": "Logout cleared session cookie; guest Add to Cart opened Sign In dialog; GET /api/cart returned HTTP 401.",
    "TC-09": "All 10 products rendered with accurate prices, studio photos (0 broken), and In Stock / Low Stock / Out of Stock badges.",
    "TC-10": "Quantum Mechanical Keyboard displayed 'Out of Stock' badge with disabled quantity input and disabled button.",
    "TC-11": "Searching 'anc' (Match Case unchecked) returned 1 product: ProNoise ANC Headphones ($149.99).",
    "TC-12": "With Match Case checked, 'anc' returned 0 products (empty state) while 'ANC' returned ProNoise ANC Headphones.",
    "TC-13": "Query 'NonExistentGadgetXYZ' showed 0 products and empty-state panel; Clear all filters restored all 10 products.",
    "TC-14": "PERIPHERALS showed 2 items; checking In stock only narrowed results to 1 item: GlidePro Wireless Mouse ($64.99).",
    "TC-15": "Min $20 / Max $60 returned exactly 3 in-range products ($34.99, $49.99, $59.99); out-of-range items excluded.",
    "TC-16": "Min 200 > Max 50 and Min -10 both returned HTTP 400 with exact inline filter validation error messages.",
    "TC-17": "Price Asc ($19.99-$299.99), Price Desc ($299.99-$19.99), and Name A-Z (ChronoFit to Quantum) sorted deterministically.",
    "TC-18": "Cart badge updated to 1; Cart Drawer showed 1x ProNoise ANC Headphones, Subtotal $149.99, Free shipping, Total $149.99.",
    "TC-19": "Quantity 0 rejected with HTTP 400 toast 'Quantity must be at least 1.'; cart remained empty (badge 0).",
    "TC-20": "Quantity -2 rejected with HTTP 400 toast 'Quantity must be at least 1.'; cart remained empty (badge 0).",
    "TC-21": "UI button disabled; direct POST /api/cart/items for product_id=5 returned HTTP 400 'Product is out of stock.'",
    "TC-22": "Adding qty 3 for MagCharge Dock (stock 2) returned HTTP 400 'Requested quantity exceeds available stock (2 available).'",
    "TC-23": "Incrementing to 2 updated total to $299.98; qty 0 and qty 9 (stock 8) both rejected cleanly with HTTP 400.",
    "TC-25": "Multi-item cart persisted after F5 reload; Remove deleted PulseBuds ($149.99 left); Clear Cart emptied cart to 0.",
    "TC-26": "SAVE10 returned HTTP 200; applied badge SAVE10, Discount -$15.00, and updated Grand Total to $134.99.",
    "TC-27": "EXPIRED20 returned HTTP 400 with inline error 'Promo code has expired.'; Total stayed $149.99.",
    "TC-28": "FAKE99 returned HTTP 404 ('Promo code not found.'); SAVE10 on empty cart (BS-2) returned HTTP 400.",
    "TC-30": "Updating Headphones qty 1 -> 2 recalculated Subtotal $299.98, SAVE10 Discount -$30.00, and Total $269.98.",
    "TC-31": "Manual Remove reverted Total to $119.98; removing last cart item cleared active SAVE10 promo and reset Total to $0.00.",
    "TC-32": "HTTP 422 returned inline errors for full_name, shipping_address, city, and postal_code; stock remained 8.",
    "TC-33": "9-digit and 16-digit phones returned HTTP 422; valid 10-digit '512-555-0199' passed and created order (HTTP 201).",
    "TC-34": "15-digit and 17-digit cards returned HTTP 422; valid 16-digit card succeeded (HTTP 201) with masked last 4 digits.",
    "TC-35": "2-digit and 5-digit CVVs returned HTTP 422; valid 4-digit CVV '1234' passed and created order (HTTP 201).",
    "TC-36": "Expiry '13/28' and '1228' both returned HTTP 422 'Expiry date must be in MM/YY format.'; stock remained 8.",
    "TC-38": "Empty-cart checkout returned HTTP 400; insufficient-stock checkout returned HTTP 409 Conflict with full rollback.",
    "TC-39": "HTTP 201 Created; receipt displayed GS-2026-0001, masked card 4242, SAVE10 -$12.00, Total $107.98; Dock stock 2 -> 0.",
    "TC-40": "Catalog showed Headphones 'In Stock (7)'; Order History displayed GS-2026-0001 (Confirmed, $149.99, card 4242).",
}

DEFECTS = [
    {
        "id": "DEF-01",
        "tc": "TC-29",
        "req": "FR-14",
        "module": "Promo Engine",
        "summary": "Promo code lookup rejects valid codes with lowercase letters or leading/trailing whitespace",
        "severity": "Medium",
        "priority": "P2",
        "found_in": "Build v1.0",
        "found_date": "Nov 26, 2026",
        "reported_by": "Abdul Rafay Tariq",
        "steps": "1. Load BS-3 (1x Headphones in cart).\n2. Open Cart Drawer.\n3. Enter 'save10' or ' SAVE10 ' in Promo Code and click Apply.",
        "expected": "Code is trimmed and uppercased to 'SAVE10'; 10% discount (-$15.00) applied.",
        "actual": "API returned HTTP 404 'Promo code not found.'; discount remained $0.00.",
        "root_cause": "backend/routers/cart_routes.py queried promo_codes directly with raw payload.code without calling .strip().upper().",
        "fixed_in": "Build v1.1",
        "verified_by": "Abdul Rafay Tariq (Nov 28, 2026)",
        "status": "Closed - Verified",
    },
    {
        "id": "DEF-02",
        "tc": "TC-24",
        "req": "FR-9",
        "module": "Shopping Cart",
        "summary": "Repeated Add-to-Cart allows cumulative cart quantity to exceed available product stock",
        "severity": "High",
        "priority": "P1",
        "found_in": "Build v1.0",
        "found_date": "Nov 25, 2026",
        "reported_by": "Abdul Rafay Tariq",
        "steps": "1. Load BS-4 (2x MagCharge 3-in-1 Dock in cart; stock = 2).\n2. On catalog card for MagCharge Dock, leave qty = 1 and click Add to Cart.",
        "expected": "API returns HTTP 400 rejecting cumulative quantity 3 > stock 2; cart stays at 2.",
        "actual": "API returned HTTP 200 OK and updated cart quantity to 3 despite stock = 2.",
        "root_cause": "backend/routers/cart_routes.py compared incoming payload.quantity > available_stock instead of (existing_qty + payload.quantity) > available_stock.",
        "fixed_in": "Build v1.1",
        "verified_by": "Abdul Rafay Tariq (Nov 28, 2026)",
        "status": "Closed - Verified",
    },
    {
        "id": "DEF-03",
        "tc": "TC-37",
        "req": "FR-16",
        "module": "Checkout & Orders",
        "summary": "Checkout card expiry validation checks MM/YY syntax only and accepts expired past dates",
        "severity": "High",
        "priority": "P1",
        "found_in": "Build v1.0",
        "found_date": "Nov 26, 2026",
        "reported_by": "Abdul Rafay Tariq",
        "steps": "1. Load BS-3 and open Checkout.\n2. Fill valid shipping, 16-digit card, and CVV.\n3. Enter past expiry '01/20' and click Place Order.",
        "expected": "API returns HTTP 422 'Card has expired. Please use a valid future expiry date.'; stock remains 8.",
        "actual": "API accepted '01/20', returned HTTP 201 Created, confirmed order, and decremented stock to 7.",
        "root_cause": "backend/models.py CheckoutRequest.validate_card_expiry checked MM/YY regex format without comparing (year, month) against current UTC month/year.",
        "fixed_in": "Build v1.1",
        "verified_by": "Abdul Rafay Tariq (Nov 28, 2026)",
        "status": "Closed - Verified",
    },
]


def estimate_row_height(texts: list[str], col_widths: list[float], min_h: float = 24.0) -> float:
    max_lines = 1
    for text, width in zip(texts, col_widths):
        eff_chars = max(10, int(width * 0.92))
        lines = 0
        for paragraph in str(text).split("\n"):
            lines += max(1, math.ceil(len(paragraph) / eff_chars))
        if lines > max_lines:
            max_lines = lines
    return max(min_h, max_lines * 14.5 + 8)


def configure_print(ws) -> None:
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


def populate_cycle_sheet(wb: Workbook, sheet_name: str, build_label: str, is_cycle1: bool) -> None:
    ws = wb.create_sheet(title=sheet_name)
    ws.views.sheetView[0].showGridLines = True
    configure_print(ws)

    # Banner rows
    ws.merge_cells("A1:K1")
    ws["A1"] = f"Gadgets Store — Test Log Report ({build_label})"
    ws["A1"].font = FONT_TITLE
    ws["A1"].alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 28

    ws.merge_cells("A2:K2")
    subtitle = (
        "Cycle 1 Functional Execution (Nov 25–26, 2026) | Executor: Abdul Rafay Tariq (24K-3061) | Browsers: Mozilla Firefox & Chromium"
        if is_cycle1
        else "Cycle 2 Regression Execution (Nov 28, 2026) | Executor: Abdul Rafay Tariq (24K-3061) | Browsers: Mozilla Firefox & Chromium"
    )
    ws["A2"] = subtitle
    ws["A2"].font = FONT_SUBTITLE
    ws.row_dimensions[2].height = 19
    ws.row_dimensions[3].height = 8

    # Exact 7 required columns first (A..G) + supporting audit columns (H..K)
    headers = [
        "Test Case ID",
        "Requirement ID",
        "Test Description",
        "Test Data",
        "Expected Result",
        "Actual Result",
        "Pass/Fail",
        "Module",
        "Base State",
        "Execution Date",
        "Executed By",
    ]
    widths = [13, 14, 34, 30, 38, 40, 12, 18, 12, 15, 20]

    for col_idx, (h, w) in enumerate(zip(headers, widths), start=1):
        cell = ws.cell(row=4, column=col_idx, value=h)
        cell.font = FONT_HDR
        cell.fill = FILL_NAVY
        cell.border = HDR_BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(col_idx)].width = w
    ws.row_dimensions[4].height = 28

    for idx, tc in enumerate(TEST_CASES_DATA):
        row_num = 5 + idx
        tc_id = tc["id"]
        expected_str = " ".join(f"{i}. {e}" for i, e in enumerate(tc["expected_results"], start=1))

        if is_cycle1 and tc_id in CYCLE1_FAILURES:
            actual_str = CYCLE1_FAILURES[tc_id]
            status_val = "Fail"
        elif (not is_cycle1) and tc_id in CYCLE2_REGRESSION_ACTUALS:
            actual_str = CYCLE2_REGRESSION_ACTUALS[tc_id]
            status_val = "Pass"
        else:
            actual_str = PASS_ACTUALS[tc_id]
            status_val = "Pass"

        if is_cycle1:
            exec_date = "Nov 25, 2026" if idx < 25 else "Nov 26, 2026"
        else:
            exec_date = "Nov 28, 2026"

        row_vals = [
            tc_id,
            tc["req_id"],
            tc["title"],
            tc["test_data"],
            expected_str,
            actual_str,
            status_val,
            tc["module"],
            tc["base_state"],
            exec_date,
            "Abdul Rafay Tariq",
        ]

        is_alt = idx % 2 == 1
        for col_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(row=row_num, column=col_idx, value=val)
            cell.border = CELL_BORDER
            if col_idx in (1, 2, 7, 9, 10):
                cell.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
            else:
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

            if col_idx == 7:
                if status_val == "Pass":
                    cell.fill = FILL_PASS
                    cell.font = FONT_PASS
                else:
                    cell.fill = FILL_FAIL
                    cell.font = FONT_FAIL
            else:
                if is_alt:
                    cell.fill = FILL_ZEBRA
                cell.font = FONT_BOLD if col_idx == 1 else FONT_BODY

        ws.row_dimensions[row_num].height = estimate_row_height(row_vals, widths, min_h=30.0)

    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:K{4 + len(TEST_CASES_DATA)}"


def populate_defect_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet(title="Defect Report")
    ws.views.sheetView[0].showGridLines = True
    configure_print(ws)

    ws.merge_cells("A1:L1")
    ws["A1"] = "Gadgets Store — Defect Log (Discovered in Cycle 1 Build v1.0 & Verified in Build v1.1)"
    ws["A1"].font = FONT_TITLE
    ws.row_dimensions[1].height = 28

    ws.merge_cells("A2:L2")
    ws["A2"] = "Triaged by Danish Ahmed (Test Lead) | Reported & Verified by Abdul Rafay Tariq (Test Executor)"
    ws["A2"].font = FONT_SUBTITLE
    ws.row_dimensions[2].height = 19
    ws.row_dimensions[3].height = 8

    headers = [
        "Defect ID",
        "Linked TC",
        "Req ID",
        "Module",
        "Summary",
        "Severity",
        "Priority",
        "Steps to Reproduce",
        "Expected vs Actual",
        "Root Cause",
        "Fixed In",
        "Status",
    ]
    widths = [11, 11, 10, 17, 30, 11, 10, 34, 34, 34, 12, 18]

    for c_i, (h, w) in enumerate(zip(headers, widths), start=1):
        cell = ws.cell(row=4, column=c_i, value=h)
        cell.font = FONT_HDR
        cell.fill = FILL_NAVY
        cell.border = HDR_BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(c_i)].width = w
    ws.row_dimensions[4].height = 28

    for idx, d in enumerate(DEFECTS):
        r = 5 + idx
        exp_act = f"Expected: {d['expected']}\nActual: {d['actual']}"
        vals = [
            d["id"],
            d["tc"],
            d["req"],
            d["module"],
            d["summary"],
            d["severity"],
            d["priority"],
            d["steps"],
            exp_act,
            d["root_cause"],
            d["fixed_in"],
            d["status"],
        ]
        for c_i, val in enumerate(vals, start=1):
            cell = ws.cell(row=r, column=c_i, value=val)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(
                horizontal="center" if c_i in (1, 2, 3, 6, 7, 11, 12) else "left",
                vertical="top",
                wrap_text=True,
            )
            if c_i == 6:
                if val == "High":
                    cell.fill = PatternFill("solid", fgColor=HEX_HIGH_BG)
                    cell.font = Font(name="Calibri", size=9.5, bold=True, color=HEX_HIGH_FG)
                else:
                    cell.fill = PatternFill("solid", fgColor=HEX_MED_BG)
                    cell.font = Font(name="Calibri", size=9.5, bold=True, color=HEX_MED_FG)
            elif c_i == 12:
                cell.fill = FILL_PASS
                cell.font = FONT_PASS
            else:
                if idx % 2 == 1:
                    cell.fill = FILL_ZEBRA
                cell.font = FONT_BOLD if c_i == 1 else FONT_BODY

        ws.row_dimensions[r].height = estimate_row_height(vals, widths, min_h=56.0)

    ws.freeze_panes = "A5"


def populate_summary_dashboard(wb: Workbook) -> None:
    ws = wb.active
    ws.title = "Summary Dashboard"
    ws.views.sheetView[0].showGridLines = True
    configure_print(ws)

    col_widths = [24, 16, 16, 16, 16, 16, 18]
    for i, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    ws.merge_cells("A1:G1")
    ws["A1"] = "Gadgets Store — Test Log Executive Summary Dashboard"
    ws["A1"].font = FONT_TITLE
    ws.row_dimensions[1].height = 30

    ws.merge_cells("A2:G2")
    ws["A2"] = "Project: Gadgets Store — Mini E-Commerce Storefront  |  Testing Window: Nov 23 – Nov 29, 2026"
    ws["A2"].font = FONT_SUBTITLE
    ws.row_dimensions[2].height = 20

    # Section 1: Cycle Comparison KPI Table (Dynamic Excel Formulas)
    ws["A4"] = "1. Execution Cycle Summary (Live Formulas)"
    ws["A4"].font = FONT_SEC
    ws.row_dimensions[4].height = 22

    s1_headers = ["Execution Cycle", "Build", "Total Cases", "Passed", "Failed", "Pass Rate", "Release Gate"]
    for i, h in enumerate(s1_headers, start=1):
        c = ws.cell(row=5, column=i, value=h)
        c.font = FONT_HDR
        c.fill = FILL_NAVY
        c.border = HDR_BORDER
        c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[5].height = 26

    c1_sheet = "'Cycle 1 - Build v1.0'"
    c2_sheet = "'Cycle 2 - Build v1.1'"
    cycle_rows = [
        [
            "Cycle 1 — Functional Testing",
            "Build v1.0",
            f"=COUNTA({c1_sheet}!A5:A44)",
            f'=COUNTIF({c1_sheet}!G5:G44,"Pass")',
            f'=COUNTIF({c1_sheet}!G5:G44,"Fail")',
            "=IF(C6=0,0,D6/C6)",
            '=IF(E6=0,"APPROVED","HELD (3 Defects)")',
        ],
        [
            "Cycle 2 — Regression Testing",
            "Build v1.1",
            f"=COUNTA({c2_sheet}!A5:A44)",
            f'=COUNTIF({c2_sheet}!G5:G44,"Pass")',
            f'=COUNTIF({c2_sheet}!G5:G44,"Fail")',
            "=IF(C7=0,0,D7/C7)",
            '=IF(E7=0,"APPROVED","HELD")',
        ],
    ]

    for r_offset, vals in enumerate(cycle_rows):
        r = 6 + r_offset
        ws.row_dimensions[r].height = 24
        for c_i, val in enumerate(vals, start=1):
            cell = ws.cell(row=r, column=c_i, value=val)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(horizontal="left" if c_i == 1 else "center", vertical="center")
            cell.font = FONT_BOLD if c_i in (1, 6, 7) else FONT_BODY
            if c_i == 6:
                cell.number_format = "0.0%"
            if c_i == 7:
                cell.fill = FILL_FAIL if r_offset == 0 else FILL_PASS
                cell.font = FONT_FAIL if r_offset == 0 else FONT_PASS
            elif r_offset == 1:
                cell.fill = FILL_ZEBRA

    # Section 2: Per-Module Breakdown (COUNTIFS Formulas)
    ws["A9"] = "2. Module-Wise Breakdown (Cycle 1 vs. Cycle 2)"
    ws["A9"].font = FONT_SEC
    ws.row_dimensions[9].height = 22

    s2_headers = ["Module", "Total Cases", "v1.0 Passed", "v1.0 Failed", "v1.1 Passed", "v1.1 Failed", "v1.1 Pass Rate"]
    for i, h in enumerate(s2_headers, start=1):
        c = ws.cell(row=10, column=i, value=h)
        c.font = FONT_HDR
        c.fill = FILL_NAVY
        c.border = HDR_BORDER
        c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[10].height = 26

    modules = ["Authentication", "Product Catalog", "Shopping Cart", "Promo Engine", "Checkout & Orders"]
    for idx, mod in enumerate(modules):
        r = 11 + idx
        ws.row_dimensions[r].height = 22
        vals = [
            mod,
            f'=COUNTIF({c1_sheet}!H5:H44,A{r})',
            f'=COUNTIFS({c1_sheet}!H5:H44,A{r},{c1_sheet}!G5:G44,"Pass")',
            f'=COUNTIFS({c1_sheet}!H5:H44,A{r},{c1_sheet}!G5:G44,"Fail")',
            f'=COUNTIFS({c2_sheet}!H5:H44,A{r},{c2_sheet}!G5:G44,"Pass")',
            f'=COUNTIFS({c2_sheet}!H5:H44,A{r},{c2_sheet}!G5:G44,"Fail")',
            f"=IF(B{r}=0,0,E{r}/B{r})",
        ]
        for c_i, val in enumerate(vals, start=1):
            cell = ws.cell(row=r, column=c_i, value=val)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(horizontal="left" if c_i == 1 else "center", vertical="center")
            cell.font = FONT_BOLD if c_i == 1 else FONT_BODY
            if idx % 2 == 1:
                cell.fill = FILL_ZEBRA
            if c_i == 7:
                cell.number_format = "0.0%"

    # Totals row
    tot_r = 16
    ws.row_dimensions[tot_r].height = 24
    tot_vals = [
        "TOTAL",
        "=SUM(B11:B15)",
        "=SUM(C11:C15)",
        "=SUM(D11:D15)",
        "=SUM(E11:E15)",
        "=SUM(F11:F15)",
        "=IF(B16=0,0,E16/B16)",
    ]
    for c_i, val in enumerate(tot_vals, start=1):
        cell = ws.cell(row=tot_r, column=c_i, value=val)
        cell.border = HDR_BORDER
        cell.fill = FILL_SUBHDR
        cell.font = FONT_BOLD
        cell.alignment = Alignment(horizontal="left" if c_i == 1 else "center", vertical="center")
        if c_i == 7:
            cell.number_format = "0.0%"

    # Section 3: QA Team Sign-Off
    ws["A18"] = "3. Project Team & Final Sign-Off"
    ws["A18"].font = FONT_SEC
    ws.row_dimensions[18].height = 22

    sign_headers = ["Role", "Team Member", "Roll Number", "Sign-Off Date", "Release Decision"]
    for i, h in enumerate(sign_headers, start=1):
        c = ws.cell(row=19, column=i, value=h)
        c.font = FONT_HDR
        c.fill = FILL_NAVY
        c.border = HDR_BORDER
        c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[19].height = 25

    sign_rows = [
        ["Test Lead", "Danish Ahmed", "24K-3025", "Nov 29, 2026", "Approved (Build v1.1)"],
        ["Test Designer", "Mohammad Shahzaib", "23I-3087", "Nov 29, 2026", "Approved (Build v1.1)"],
        ["Test Executor", "Abdul Rafay Tariq", "24K-3061", "Nov 29, 2026", "Approved (Build v1.1)"],
    ]
    for idx, vals in enumerate(sign_rows):
        r = 20 + idx
        ws.row_dimensions[r].height = 23
        for c_i, val in enumerate(vals, start=1):
            cell = ws.cell(row=r, column=c_i, value=val)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(horizontal="center" if c_i in (3, 4, 5) else "left", vertical="center")
            if c_i == 5:
                cell.fill = FILL_PASS
                cell.font = FONT_PASS
            else:
                if idx % 2 == 1:
                    cell.fill = FILL_ZEBRA
                cell.font = FONT_BOLD if c_i == 1 else FONT_BODY


def build_excel_report() -> None:
    wb = Workbook()
    populate_summary_dashboard(wb)
    populate_cycle_sheet(wb, "Cycle 1 - Build v1.0", "Cycle 1 · Build v1.0", is_cycle1=True)
    populate_defect_sheet(wb)
    populate_cycle_sheet(wb, "Cycle 2 - Build v1.1", "Cycle 2 · Build v1.1 Regression", is_cycle1=False)

    XLSX_OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(XLSX_OUT))
    print(f"Generated XLSX: {XLSX_OUT} ({XLSX_OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_excel_report()
