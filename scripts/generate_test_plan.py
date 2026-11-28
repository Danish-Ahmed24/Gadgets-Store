"""Generate a publication-grade Microsoft Word Software Test Plan (docs/sqe/01_Test_Plan.docx)."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "docs" / "sqe" / "01_Test_Plan.docx"

NAVY = RGBColor(0x23, 0x3C, 0x6B)
DARK = RGBColor(0x12, 0x12, 0x12)
MUTED = RGBColor(0x5B, 0x64, 0x74)
CORAL = RGBColor(0xF1, 0x53, 0x53)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

HEX_NAVY = "233C6B"
HEX_ZEBRA = "F4F6FA"
HEX_BORDER = "D0D7E2"
HEX_ACCENT_BG = "EEF2F9"


def set_cell_shading(cell, fill_hex: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tc_pr.append(shd)


def set_cell_margins(cell, top: int = 80, bottom: int = 80, left: int = 110, right: int = 110) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def set_table_borders(table, color: str = HEX_BORDER) -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f"""
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>
            <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{HEX_NAVY}"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
            <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
        </w:tblBorders>
        """
    )
    tbl_pr.append(borders)


def prevent_row_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def repeat_header_row(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))


def add_page_number_field(run) -> None:
    fld_char_begin = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instr_text = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fld_char_sep = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fld_char_end = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_sep)
    run._r.append(fld_char_end)


def add_numpages_field(run) -> None:
    fld_char_begin = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instr_text = parse_xml(r'<w:instrText %s xml:space="preserve"> NUMPAGES </w:instrText>' % nsdecls("w"))
    fld_char_sep = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fld_char_end = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_sep)
    run._r.append(fld_char_end)


def add_section_heading(doc: Document, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    p_pr = p._p.get_or_add_pPr()
    p_bdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="4" w:color="{HEX_NAVY}"/></w:pBdr>'
    )
    p_pr.append(p_bdr)
    run = p.add_run(title)
    run.font.name = "Calibri"
    run.font.size = Pt(15)
    run.font.bold = True
    run.font.color.rgb = NAVY


def add_subheading(doc: Document, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(title)
    run.font.name = "Calibri"
    run.font.size = Pt(11.5)
    run.font.bold = True
    run.font.color.rgb = DARK


def add_body(doc: Document, text: str, space_after: float = 6) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(10.5)
    run.font.color.rgb = DARK


def add_bullet(doc: Document, lead: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.12
    r1 = p.add_run(lead)
    r1.font.name = "Calibri"
    r1.font.size = Pt(10.2)
    r1.font.bold = True
    r1.font.color.rgb = DARK
    r2 = p.add_run(text)
    r2.font.name = "Calibri"
    r2.font.size = Pt(10.2)
    r2.font.color.rgb = DARK


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    center_cols: set[int] | None = None,
    font_size: float = 9.0,
) -> None:
    center_cols = center_cols or set()
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    # Header row
    hdr_row = table.rows[0]
    repeat_header_row(hdr_row)
    prevent_row_split(hdr_row)
    for idx, heading in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = Inches(col_widths[idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, HEX_NAVY)
        set_cell_margins(cell, top=90, bottom=90, left=100, right=100)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        if idx in center_cols:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(heading)
        run.font.name = "Calibri"
        run.font.size = Pt(font_size)
        run.font.bold = True
        run.font.color.rgb = WHITE

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        prevent_row_split(row)
        is_alt = r_idx % 2 == 1
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = Inches(col_widths[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if is_alt:
                set_cell_shading(cell, HEX_ZEBRA)
            set_cell_margins(cell, top=65, bottom=65, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            if c_idx in center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.font.name = "Calibri"
            run.font.size = Pt(font_size)
            run.font.color.rgb = DARK
            if c_idx == 0:
                run.font.bold = True

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


BASE_STATES = [
    ["BS-1", "Logged-Out Guest", "No active session cookie", "No active cart", "10 seeded products at initial stock; 0 orders"],
    ["BS-2", "Logged-In Empty Cart", "Signed in as alex.tester@gadgets-store.test", "0 items; no promo applied", "10 seeded products at initial stock; 0 orders"],
    ["BS-3", "Logged-In Cart (1 Item)", "Signed in as Alex Tester", "1x ProNoise ANC Headphones ($149.99, stock 8); no promo", "Initial stock intact; 0 orders"],
    ["BS-4", "Logged-In Max-Stock Cart + Promo", "Signed in as Alex Tester", "2x MagCharge 3-in-1 Dock ($59.99, stock 2); SAVE10 active (-$12.00)", "Initial stock intact; 0 orders"],
    ["BS-5", "Out-of-Stock & Low-Stock Focus", "Signed in as Alex Tester", "0 items; no promo", "Keyboard stock=0; NanoDash 4K Action Cam stock=1"],
    ["BS-6", "Post-Checkout Completed Order", "Signed in as Alex Tester", "0 items; promo cleared", "1 confirmed order (GS-2026-0001); Headphones stock=7"],
]

TEST_CASES = [
    ["TC-01", "Authentication", "Verify successful user registration with valid name, email, and password", "FR-1", "BS-1", "ECP (Valid)"],
    ["TC-02", "Authentication", "Verify signup rejects invalid email format", "FR-1", "BS-1", "ECP (Invalid)"],
    ["TC-03", "Authentication", "Verify signup rejects password shorter than 8 characters (7-char boundary)", "FR-1", "BS-1", "BVA"],
    ["TC-04", "Authentication", "Verify signup rejects password missing a numeric digit", "FR-1", "BS-1", "ECP (Invalid)"],
    ["TC-05", "Authentication", "Verify signup rejects duplicate email case-insensitively with HTTP 409", "FR-1", "BS-1", "Negative"],
    ["TC-06", "Authentication", "Verify valid login (case-insensitive email) and session persistence after reload", "FR-2, FR-3", "BS-1", "State Transition"],
    ["TC-07", "Authentication", "Verify login rejects wrong password and unknown email with generic error", "FR-2", "BS-1", "Negative / Security"],
    ["TC-08", "Authentication", "Verify logout invalidates session and guest guard blocks cart/order access", "FR-3, FR-4", "BS-2", "State Transition"],
    ["TC-09", "Product Catalog", "Verify catalog renders all 10 products with accurate prices, images, and stock badges", "FR-5", "BS-1", "Positive"],
    ["TC-10", "Product Catalog", "Verify out-of-stock product (stock = 0) disables Add-to-Cart control", "FR-5", "BS-5", "BVA"],
    ["TC-11", "Product Catalog", "Verify default case-insensitive search ('anc') matches uppercase 'ANC'", "FR-6", "BS-1", "Positive"],
    ["TC-12", "Product Catalog", "Verify case-sensitive search (Match Case checked) distinguishes 'anc' vs 'ANC'", "FR-6", "BS-1", "Decision Table"],
    ["TC-13", "Product Catalog", "Verify unmatched search query displays clear empty-state message", "FR-6", "BS-1", "Negative"],
    ["TC-14", "Product Catalog", "Verify category filter pill and In stock only toggle combine using logical AND", "FR-7", "BS-1", "Decision Table"],
    ["TC-15", "Product Catalog", "Verify valid price range filter ($20 - $60) returns only products within bounds", "FR-7", "BS-1", "BVA"],
    ["TC-16", "Product Catalog", "Verify invalid price filters (min > max and negative price) show validation error", "FR-7", "BS-1", "Negative / BVA"],
    ["TC-17", "Product Catalog", "Verify deterministic sorting (Price Low-High, Price High-Low, Name A-Z)", "FR-8", "BS-1", "Positive"],
    ["TC-18", "Shopping Cart", "Verify adding 1 in-stock item updates cart badge, drawer, and subtotal", "FR-9, FR-12", "BS-2", "Positive"],
    ["TC-19", "Shopping Cart", "Verify adding quantity 0 is rejected with validation error", "FR-9", "BS-2", "BVA"],
    ["TC-20", "Shopping Cart", "Verify adding negative quantity (-2) is rejected", "FR-9", "BS-2", "BVA / Negative"],
    ["TC-21", "Shopping Cart", "Verify adding an out-of-stock product (id = 5, stock = 0) is rejected", "FR-9", "BS-5", "Negative"],
    ["TC-22", "Shopping Cart", "Verify single add request exceeding available stock (qty = 3, stock = 2) is rejected", "FR-9", "BS-2", "BVA"],
    ["TC-23", "Shopping Cart", "Verify cart quantity update recalculates subtotal and rejects 0 or > stock", "FR-10, FR-12", "BS-3", "BVA"],
    ["TC-24", "Shopping Cart", "Verify repeated Add-to-Cart cannot exceed cumulative available stock (2 + 1 > 2)", "FR-9", "BS-4", "BVA / Stateful"],
    ["TC-25", "Shopping Cart", "Verify removing an item, clearing cart, and cart persistence across reload/re-login", "FR-11, FR-12", "BS-3", "State Transition"],
    ["TC-26", "Promo Engine", "Verify applying valid promo code SAVE10 deducts 10% (-$15.00 on $149.99)", "FR-13", "BS-3", "Positive"],
    ["TC-27", "Promo Engine", "Verify applying expired promo code EXPIRED20 is rejected as expired", "FR-14", "BS-3", "Negative"],
    ["TC-28", "Promo Engine", "Verify unknown code (FAKE99) and promo application on empty cart are rejected", "FR-14", "BS-2/BS-3", "Negative"],
    ["TC-29", "Promo Engine", "Verify promo code input trims whitespace and matches case-insensitively", "FR-14", "BS-3", "ECP (Input Norm.)"],
    ["TC-30", "Promo Engine", "Verify updating cart item quantity dynamically recalculates active promo discount", "FR-15", "BS-3", "State Transition"],
    ["TC-31", "Promo Engine", "Verify removing promo code and removing last cart item reset discount to $0.00", "FR-15", "BS-4", "State Transition"],
    ["TC-32", "Checkout & Orders", "Verify checkout rejects missing or too-short required shipping fields", "FR-16", "BS-3", "Negative"],
    ["TC-33", "Checkout & Orders", "Verify phone validation boundaries (rejects 9 & 16 digits; accepts 10-15 digits)", "FR-16", "BS-3", "BVA"],
    ["TC-34", "Checkout & Orders", "Verify card number length validation (rejects 15 & 17 digits; accepts 16 digits)", "FR-16", "BS-3", "BVA"],
    ["TC-35", "Checkout & Orders", "Verify CVV validation (rejects 2 & 5 digits; accepts 3 or 4 digits)", "FR-16", "BS-3", "BVA"],
    ["TC-36", "Checkout & Orders", "Verify card expiry syntax rejects invalid month (13/28) and bad format (1228)", "FR-16", "BS-3", "ECP (Invalid)"],
    ["TC-37", "Checkout & Orders", "Verify checkout rejects expired past card expiry date (01/20) without deducting stock", "FR-16", "BS-3", "BVA (Temporal)"],
    ["TC-38", "Checkout & Orders", "Verify checkout rejects empty cart and returns HTTP 409 when cart exceeds stock", "FR-17", "BS-2/BS-4", "Negative"],
    ["TC-39", "Checkout & Orders", "Verify valid checkout deducts stock (2 -> 0), clears cart/promo, masks card, shows receipt", "FR-17, FR-18", "BS-4", "E2E Positive"],
    ["TC-40", "Checkout & Orders", "Verify post-checkout catalog reflects decremented stock and Order History lists order", "FR-19", "BS-6", "State Transition"],
]


def build_test_plan() -> None:
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
        section.different_first_page_header_footer = True

        # Header (subsequent pages)
        hdr = section.header
        hp = hdr.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run("Gadgets Store — Software Test Plan (v1.0)")
        hr.font.name = "Calibri"
        hr.font.size = Pt(8.5)
        hr.font.color.rgb = MUTED

        # Footer (subsequent pages)
        ftr = section.footer
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r_a = fp.add_run("Page ")
        r_a.font.name = "Calibri"
        r_a.font.size = Pt(8.5)
        r_a.font.color.rgb = MUTED
        r_p = fp.add_run()
        r_p.font.name = "Calibri"
        r_p.font.size = Pt(8.5)
        r_p.font.color.rgb = MUTED
        add_page_number_field(r_p)
        r_b = fp.add_run(" of ")
        r_b.font.name = "Calibri"
        r_b.font.size = Pt(8.5)
        r_b.font.color.rgb = MUTED
        r_n = fp.add_run()
        r_n.font.name = "Calibri"
        r_n.font.size = Pt(8.5)
        r_n.font.color.rgb = MUTED
        add_numpages_field(r_n)

    # ==================== COVER PAGE ====================
    accent_bar = doc.add_table(rows=1, cols=1)
    accent_bar.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = accent_bar.cell(0, 0)
    c.width = Inches(7.0)
    set_cell_shading(c, HEX_NAVY)
    set_cell_margins(c, top=40, bottom=40, left=0, right=0)
    c.paragraphs[0].paragraph_format.space_after = Pt(0)

    for _ in range(4):
        doc.add_paragraph()

    p_kicker = doc.add_paragraph()
    p_kicker.paragraph_format.space_after = Pt(6)
    rk = p_kicker.add_run("QUALITY ASSURANCE DOCUMENTATION")
    rk.font.name = "Calibri"
    rk.font.size = Pt(11)
    rk.font.bold = True
    rk.font.color.rgb = CORAL

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run("Software Test Plan")
    rt.font.name = "Calibri"
    rt.font.size = Pt(32)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(4)
    rs = p_sub.add_run("Gadgets Store — Mini E-Commerce Storefront")
    rs.font.name = "Calibri"
    rs.font.size = Pt(16)
    rs.font.color.rgb = DARK

    p_ver = doc.add_paragraph()
    p_ver.paragraph_format.space_after = Pt(28)
    rv = p_ver.add_run("Version 1.0  |  Testing Window: November 23 – November 29, 2026")
    rv.font.name = "Calibri"
    rv.font.size = Pt(10.5)
    rv.font.color.rgb = MUTED

    p_team_lbl = doc.add_paragraph()
    p_team_lbl.paragraph_format.space_after = Pt(6)
    rtl = p_team_lbl.add_run("Project Team")
    rtl.font.name = "Calibri"
    rtl.font.size = Pt(12)
    rtl.font.bold = True
    rtl.font.color.rgb = NAVY

    add_styled_table(
        doc,
        headers=["Team Member", "Roll Number", "Assigned Role"],
        rows=[
            ["Danish Ahmed", "24K-3025", "Test Lead"],
            ["Mohammad Shahzaib", "23I-3087", "Test Designer"],
            ["Abdul Rafay Tariq", "24K-3061", "Test Executor"],
        ],
        col_widths=[2.7, 1.8, 2.5],
        center_cols={1},
        font_size=10.5,
    )

    doc.add_page_break()

    # ==================== 1. PURPOSE ====================
    add_section_heading(doc, "1. Purpose")
    add_body(
        doc,
        "Gadgets Store is a local-first web-based Mini E-Commerce Storefront developed with Python (FastAPI), SQLite, and modular Vanilla HTML5/CSS3/JavaScript. The application allows users to create accounts and sign in securely, browse and filter a catalog of tech gadgets, manage a persistent shopping cart, apply promotional discount codes, and complete orders with shipping/payment validation and automatic stock deduction.",
    )
    add_body(
        doc,
        "This Test Plan defines the test scope, catalog of test cases and base states, testing approach, suspension and resumption rules, environment requirements, schedule, objective acceptance criteria, and team roles required to verify all 19 Functional Requirements (FR-1 through FR-19) across five core modules:",
    )
    add_bullet(doc, "Module 1 — Authentication (FR-1 to FR-4): ", "User registration, login, logout, session persistence, and guest route protection.")
    add_bullet(doc, "Module 2 — Product Catalog, Search & Filter (FR-5 to FR-8): ", "Product listing with stock indicators, case-insensitive/case-sensitive search, category/price/stock filtering, and deterministic sorting.")
    add_bullet(doc, "Module 3 — Shopping Cart (FR-9 to FR-12): ", "Adding, updating, and removing items, enforcing stock boundaries, cart persistence, and integer-cent subtotal calculation.")
    add_bullet(doc, "Module 4 — Promo Code Engine (FR-13 to FR-15): ", "Applying valid, expired, and unknown promo codes, discount calculation, removal, and dynamic recalculation on cart updates.")
    add_bullet(doc, "Module 5 — Checkout & Order Confirmation (FR-16 to FR-19): ", "Shipping and payment field validation, atomic stock verification and deduction, order confirmation receipt, and order history.")

    # ==================== 2. FEATURES TO BE TESTED ====================
    add_section_heading(doc, "2. Features to Be Tested")
    add_subheading(doc, "2.1 Base States Catalog (BS-1 to BS-6)")
    add_body(
        doc,
        "All test cases execute from one of six deterministic Base States to ensure repeatable, isolated outcomes. Base states can be restored cleanly prior to each test via the footer Test State Reset panel or POST /api/testing/reset?state=BS-X.",
    )
    add_styled_table(
        doc,
        headers=["State", "Name", "Auth / Session State", "Cart & Promo State", "Catalog & Order State"],
        rows=BASE_STATES,
        col_widths=[0.6, 1.35, 1.55, 1.85, 1.65],
        center_cols={0},
        font_size=8.6,
    )

    add_subheading(doc, "2.2 Master Test Case Catalog (TC-01 to TC-40)")
    add_body(
        doc,
        "The catalog below lists all 40 test cases scheduled for execution across the five application modules, traced directly to their target Functional Requirement, starting Base State, and test design technique.",
    )
    add_styled_table(
        doc,
        headers=["ID", "Module", "Test Case Title", "Req ID", "Base State", "Technique"],
        rows=TEST_CASES,
        col_widths=[0.6, 1.15, 3.05, 0.72, 0.68, 0.8],
        center_cols={0, 3, 4},
        font_size=8.4,
    )

    # ==================== 3. FEATURES NOT TO BE TESTED ====================
    add_section_heading(doc, "3. Features Not to Be Tested")
    add_subheading(doc, "3.1 Excluded System & Non-Functional Areas")
    add_bullet(doc, "Live Third-Party Payment Gateways: ", "Checkout operates in local test mode (validates syntax, lengths, and expiry, storing only the last 4 card digits). Live Stripe/PayPal processing is excluded.")
    add_bullet(doc, "Transactional Email & SMS Notifications: ", "Email/SMS delivery for registration or order confirmation is outside the local-first application scope.")
    add_bullet(doc, "Performance, Load & Stress Testing: ", "High-concurrency load simulation and throughput benchmarking are excluded.")
    add_bullet(doc, "Admin Inventory CRUD Interface: ", "Catalog inventory is initialized automatically on startup; no admin management UI is tested.")
    add_bullet(doc, "Third-Party OAuth / SSO & Native Mobile Apps: ", "Only local email/password authentication and web browsers (desktop and responsive viewports) are in scope.")

    add_subheading(doc, "3.2 Written Test Cases Excluded From Execution")
    add_body(
        doc,
        "None. All 40 written test cases (TC-01 through TC-40) are scheduled for execution; zero written test cases will be skipped.",
    )

    # ==================== 4. APPROACH ====================
    add_section_heading(doc, "4. Approach")
    add_body(
        doc,
        "Testing will follow a Dual-Cycle Manual Black-Box Testing strategy designed to verify requirement compliance, uncover functional and boundary defects in Build v1.0, and confirm full regression stability in Build v1.1.",
    )
    add_subheading(doc, "4.1 Execution Cycles")
    add_bullet(doc, "Cycle 1 — Functional Testing (Build v1.0): ", "Execute all 40 test cases (TC-01 to TC-40) and chained End-to-End Test Suites manually across Mozilla Firefox and Google Chrome/Chromium. Record exact test data, observed actual results, and Pass/Fail outcomes in the Excel Test Log Report. Triage any discovered defects by severity and priority.")
    add_bullet(doc, "Cycle 2 — Regression Testing (Build v1.1): ", "After reported Build v1.0 defects are fixed in code, re-execute all previously failed test cases along with related regression cases to ensure fixes resolve the defects cleanly without introducing regressions.")

    add_subheading(doc, "4.2 Black-Box Test Design Techniques")
    add_bullet(doc, "Equivalence Class Partitioning (ECP): ", "Group valid and invalid input domains for emails, passwords, promo codes, shipping details, and card expiry formats.")
    add_bullet(doc, "Boundary Value Analysis (BVA): ", "Test exact numeric, length, stock, and temporal boundaries: password length (7 vs 8), quantities (-2, 0, 1), stock limits (0, 1, 2, stock+1), phone digits (9, 10, 15, 16), card digits (15, 16, 17), CVV (2, 3, 4, 5), and past vs future expiry dates.")
    add_bullet(doc, "Decision Table Testing: ", "Verify multi-condition combinations including Search Query x Match Case checkbox and Category x Price Range x In-Stock-Only filters.")
    add_bullet(doc, "State Transition Testing: ", "Validate full user and cart state transitions (Guest -> Authenticated -> Cart Populated -> Promo Applied -> Order Confirmed -> Stock Decremented -> Logged Out) and browser reload persistence.")
    add_bullet(doc, "End-to-End Test Suites: ", "Execute dependent multi-step business journeys (e.g., Login -> Add Product -> Apply Promo -> Checkout -> Verify Order History -> Logout).")

    add_subheading(doc, "4.3 Defect Severity Classification")
    add_styled_table(
        doc,
        headers=["Severity", "Definition", "Illustrative Example"],
        rows=[
            ["Critical", "Application crash, server failure, data corruption, or complete workflow blocker.", "Server HTTP 500 on checkout or database initialization crash."],
            ["High", "Core business rule violation or major validation bypass impacting orders/stock.", "Cart accepts cumulative quantity exceeding stock; expired card accepted."],
            ["Medium", "Functional defect with partial workaround impacting usability or input handling.", "Valid promo code rejected when entered with spaces or lowercase letters."],
            ["Low", "Minor cosmetic misalignment, spacing issue, or wording typo with no functional impact.", "Minor alignment jitter on narrow mobile viewport."],
        ],
        col_widths=[1.0, 3.0, 3.0],
        font_size=8.8,
    )

    # ==================== 5. SUSPENSION & RESUMPTION ====================
    add_section_heading(doc, "5. Suspension Criteria and Resumption Requirements")
    add_subheading(doc, "5.1 Suspension Criteria")
    add_body(doc, "Test execution shall be halted immediately by the Test Lead if any of the following conditions occur:")
    add_bullet(doc, "Server Unavailability: ", "The local FastAPI/Uvicorn server fails to boot or GET /api/health does not return HTTP 200 OK.")
    add_bullet(doc, "Database Failure: ", "SQLite database initialization, foreign-key enforcement, or Base State reset fails.")
    add_bullet(doc, "Authentication Outage: ", "Login or session cookie persistence fails globally, blocking all authenticated cart, promo, and checkout tests (TC-18 to TC-40).")
    add_bullet(doc, "Excessive Blocking Failures: ", "Unhandled HTTP 500 errors or fatal client-side JavaScript exceptions block more than 20% (>= 8 test cases) of the active cycle.")

    add_subheading(doc, "5.2 Resumption Requirements")
    add_body(doc, "Testing may resume only when all of the following prerequisites are satisfied:")
    add_bullet(doc, "Root Cause Fix Deployed: ", "The blocking defect is fixed in code and verified locally.")
    add_bullet(doc, "Clean Environment Reset: ", "GET /api/health returns 200 OK and Base States BS-1 through BS-6 reset cleanly without errors.")
    add_bullet(doc, "Smoke Test Pass: ", "Core smoke flow (Login, Catalog Load, Add-to-Cart, Checkout) passes with zero browser console errors.")
    add_bullet(doc, "Test Lead Approval: ", "Test Lead (Danish Ahmed) formally authorizes test resumption.")

    # ==================== 6. ENVIRONMENTAL NEEDS ====================
    add_section_heading(doc, "6. Environmental Needs")
    add_styled_table(
        doc,
        headers=["Attribute", "Required Test Environment Specification"],
        rows=[
            ["Hardware", "x64 workstation/laptop, minimum 8 GB RAM, >= 500 MB free disk space"],
            ["Operating System", "Windows 11 (64-bit)"],
            ["Backend Software", "Python 3.10+ (verified on Python 3.15.0), FastAPI, Uvicorn, Pydantic v2"],
            ["Database", "SQLite 3 (local auto-seeded store.db with PRAGMA foreign_keys = ON)"],
            ["Network", "Local loopback (http://127.0.0.1:8000); no external network dependency required at runtime"],
            ["Web Browsers", "Mozilla Firefox (latest) and Google Chrome / Chromium (latest)"],
            ["Viewports", "Desktop (1440 x 900) and Mobile Responsive (390 x 844)"],
            ["QA & Reporting Tools", "Browser DevTools (Console & Network tabs), Microsoft Excel (.xlsx Test Log), FastAPI Swagger (/docs)"],
        ],
        col_widths=[1.8, 5.2],
        font_size=9.2,
    )

    # ==================== 7. SCHEDULE ====================
    add_section_heading(doc, "7. Schedule")
    add_body(
        doc,
        "The test effort spans a 7-day execution timeline starting November 23, 2026 and concluding with final sign-off on November 29, 2026.",
    )
    add_styled_table(
        doc,
        headers=["Milestone", "Date", "Owner", "Deliverable / Exit Output"],
        rows=[
            ["M1: Test Plan & Environment Setup", "Nov 23, 2026", "Danish Ahmed", "Finalized Test Plan (v1.0); verified server & DB seed"],
            ["M2: Test Case & Test Suite Design", "Nov 24, 2026", "Mohammad Shahzaib", "Detailed TC-01 to TC-40 specs & dependent Test Suites"],
            ["M3: Cycle 1 Execution (Modules 1-3, v1.0)", "Nov 25, 2026", "Abdul Rafay Tariq", "Execution of TC-01 to TC-25; Cycle 1 log entries"],
            ["M4: Cycle 1 Execution (Modules 4-5) & Triage", "Nov 26, 2026", "Abdul Rafay Tariq, Danish Ahmed", "Execution of TC-26 to TC-40; triaged Build v1.0 defects"],
            ["M5: Defect Remediation (Build v1.1)", "Nov 27, 2026", "Danish Ahmed, Mohammad Shahzaib", "Patched Build v1.1 passing smoke verification"],
            ["M6: Cycle 2 Regression Testing (Build v1.1)", "Nov 28, 2026", "Abdul Rafay Tariq, Mohammad Shahzaib", "Regression verification of all failed & impacted cases"],
            ["M7: Final Test Log & QA Sign-Off", "Nov 29, 2026", "All Team Members", "Completed Excel Test Log Report & release approval"],
        ],
        col_widths=[2.15, 1.05, 1.55, 2.25],
        center_cols={1},
        font_size=8.8,
    )

    # ==================== 8. ACCEPTANCE CRITERIA ====================
    add_section_heading(doc, "8. Acceptance Criteria")
    add_body(
        doc,
        "Gadgets Store shall be approved for final release only when all objective quality criteria below are satisfied:",
    )
    add_styled_table(
        doc,
        headers=["Quality Metric", "Release Acceptance Threshold"],
        rows=[
            ["Test Execution Coverage", "100% of planned test cases (40 / 40) executed and logged"],
            ["Requirement Traceability", "100% of Functional Requirements (FR-1 to FR-19) covered by passing tests"],
            ["Overall Pass Rate", ">= 95% minimum gate; 100% (40 / 40 Pass) target achieved on Build v1.1 regression"],
            ["Critical / High Open Defects", "0 Critical and 0 High open defects"],
            ["Medium / Low Open Defects", "0 Medium open defects on Build v1.1; <= 1 non-blocking Low cosmetic defect"],
            ["Cross-Browser Compatibility", "Verified on both Mozilla Firefox and Google Chrome/Chromium with 0 console errors"],
            ["Stakeholder Sign-Off", "Formal approval signed by Test Lead, Test Designer, and Test Executor"],
        ],
        col_widths=[2.2, 4.8],
        font_size=9.2,
    )

    add_subheading(doc, "Release Sign-Off")
    add_styled_table(
        doc,
        headers=["Role", "Name", "Roll Number", "Decision", "Signature / Date"],
        rows=[
            ["Test Lead", "Danish Ahmed", "24K-3025", "Approved / Pending", ""],
            ["Test Designer", "Mohammad Shahzaib", "23I-3087", "Approved / Pending", ""],
            ["Test Executor", "Abdul Rafay Tariq", "24K-3061", "Approved / Pending", ""],
        ],
        col_widths=[1.2, 1.65, 1.05, 1.35, 1.75],
        center_cols={2},
        font_size=9.0,
    )

    # ==================== 9. ROLES AND RESPONSIBILITIES ====================
    add_section_heading(doc, "9. Roles and Responsibilities")
    add_styled_table(
        doc,
        headers=["Role", "Team Member", "Roll No.", "Responsibilities"],
        rows=[
            [
                "Test Lead",
                "Danish Ahmed",
                "24K-3025",
                "Owns and maintains the Software Test Plan; provisions and validates the local test environment; manages the 7-day testing schedule; enforces suspension and resumption criteria; triages Build v1.0 defects; coordinates Build v1.1 fixes; grants final QA release sign-off.",
            ],
            [
                "Test Designer",
                "Mohammad Shahzaib",
                "23I-3087",
                "Analyzes Functional Requirements (FR-1 to FR-19); defines deterministic Base States (BS-1 to BS-6); authors all 40 detailed test cases (TC-01 to TC-40) using ECP, BVA, Decision Table, and State Transition techniques; designs dependent End-to-End Test Suites; reviews regression coverage.",
            ],
            [
                "Test Executor",
                "Abdul Rafay Tariq",
                "24K-3061",
                "Executes manual test cases and Test Suites across Firefox and Chromium during Cycle 1 (Build v1.0) and Cycle 2 (Build v1.1); restores Base States between cases; logs exact test data, actual observed results, and Pass/Fail status in the Excel Test Log Report; documents reproducible defect steps.",
            ],
        ],
        col_widths=[1.1, 1.35, 0.85, 3.7],
        center_cols={2},
        font_size=9.0,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Generated: {OUTPUT_PATH} ({OUTPUT_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_test_plan()
