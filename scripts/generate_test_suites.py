"""Generate Deliverable 3: Software Test Suites Specification (docs/sqe/03_Test_Suites.docx & .md)."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

from scripts.sqe_catalog_data import TEST_CASES_DATA

ROOT = Path(__file__).resolve().parent.parent
DOCX_OUT = ROOT / "docs" / "sqe" / "03_Test_Suites.docx"
MD_OUT = ROOT / "docs" / "sqe" / "03_Test_Suites.md"

TC_BY_ID = {tc["id"]: tc for tc in TEST_CASES_DATA}

NAVY = RGBColor(0x23, 0x3C, 0x6B)
DARK = RGBColor(0x12, 0x12, 0x12)
MUTED = RGBColor(0x5B, 0x64, 0x74)
CORAL = RGBColor(0xF1, 0x53, 0x53)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

HEX_NAVY = "233C6B"
HEX_LABEL_BG = "EEF2F9"
HEX_ZEBRA = "F4F6FA"
HEX_BORDER = "C7D0DF"

TEST_SUITES_DATA = [
    {
        "id": "TS-01",
        "name": "End-to-End Guest-to-Purchase Flow",
        "entry_state": "BS-1 (Logged-Out Guest)",
        "exit_state": "Logged-Out Guest with 1 completed order persisted & stock decremented",
        "objective": "Verify the complete customer purchase journey from brand-new registration through product discovery, cart addition, promo discount, atomic checkout, post-order verification, and logout.",
        "dependency_rule": "Strict sequential dependency: each test case relies on the session, cart, or order state produced by the preceding case. Failure at signup (TC-01), add-to-cart (TC-18), or checkout (TC-39) blocks all downstream cases in TS-01.",
        "sequence": ["TC-01", "TC-09", "TC-11", "TC-18", "TC-26", "TC-39", "TC-40", "TC-08"],
    },
    {
        "id": "TS-02",
        "name": "Cart Persistence & Promo Lifecycle",
        "entry_state": "BS-1 (Logged-Out Guest)",
        "exit_state": "Logged-Out Guest with empty cart & promo cleared",
        "objective": "Validate authenticated cart persistence across page reloads, multi-item management, valid/expired/normalized promo code handling, dynamic discount recalculation on quantity change, and clean promo removal.",
        "dependency_rule": "Strict sequential dependency: login (TC-06) and item addition (TC-18) establish the authenticated cart required by all promo and recalculation cases (TC-26 through TC-31).",
        "sequence": ["TC-06", "TC-18", "TC-25", "TC-26", "TC-27", "TC-29", "TC-30", "TC-31", "TC-08"],
    },
    {
        "id": "TS-03",
        "name": "Catalog Discovery, Search & Filter Flow",
        "entry_state": "BS-1 (Logged-Out Guest)",
        "exit_state": "BS-1 (Filters reset, all 10 products visible)",
        "objective": "Verify guest storefront browsing, case-insensitive vs. case-sensitive search toggling, empty-state recovery, combined category and stock filtering, price range validation, and deterministic sorting.",
        "dependency_rule": "Sequential filter state dependency: catalog rendering (TC-09) must succeed first; each search/filter step verifies clean state reset before the next filter combination runs.",
        "sequence": ["TC-09", "TC-11", "TC-12", "TC-13", "TC-14", "TC-15", "TC-16", "TC-17"],
    },
    {
        "id": "TS-04",
        "name": "Inventory Boundary & Stock Ceiling Flow",
        "entry_state": "BS-1 (Logged-Out Guest)",
        "exit_state": "MagCharge 3-in-1 Dock stock decremented to 0 (Out of Stock)",
        "objective": "Validate end-to-end inventory protection across UI controls, zero/negative quantities, single and cumulative cart stock ceilings, atomic checkout conflict checks, and exact stock deduction.",
        "dependency_rule": "Strict sequential dependency: login (TC-06) unlocks cart mutations; cumulative boundary verification (TC-24) and checkout guard (TC-38) depend on exact prior cart and stock state before final deduction (TC-39).",
        "sequence": ["TC-06", "TC-10", "TC-21", "TC-19", "TC-20", "TC-22", "TC-23", "TC-24", "TC-38", "TC-39"],
    },
    {
        "id": "TS-05",
        "name": "Checkout Validation & Security Guard Flow",
        "entry_state": "BS-1 (Logged-Out Guest)",
        "exit_state": "BS-1 (Logged-Out Guest; stock untouched on all rejected checkouts)",
        "objective": "Verify authentication rejection, every shipping and payment input boundary (required fields, phone, card number, CVV, expiry syntax, and past expiry dates), and post-logout guest route protection.",
        "dependency_rule": "Strict sequential dependency: valid login (TC-06) and adding an item (TC-18) are prerequisites for reaching Checkout; every negative checkout case (TC-32 to TC-37) must reject without modifying cart or stock before logout (TC-08).",
        "sequence": ["TC-07", "TC-06", "TC-18", "TC-32", "TC-33", "TC-34", "TC-35", "TC-36", "TC-37", "TC-08"],
    },
]


def set_cell_shading(cell, fill_hex: str) -> None:
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top: int = 75, bottom: int = 75, left: int = 105, right: int = 105) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def set_table_borders(table, color: str = HEX_BORDER) -> None:
    table._tbl.tblPr.append(
        parse_xml(
            f"""
            <w:tblBorders {nsdecls("w")}>
                <w:top w:val="single" w:sz="8" w:space="0" w:color="{HEX_NAVY}"/>
                <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{HEX_NAVY}"/>
                <w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
                <w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
                <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
                <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
            </w:tblBorders>
            """
        )
    )


def prevent_row_split(row) -> None:
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def repeat_header_row(row) -> None:
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


def add_field(run, field_name: str) -> None:
    run._r.append(parse_xml(rf'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>'))
    run._r.append(parse_xml(rf'<w:instrText {nsdecls("w")} xml:space="preserve"> {field_name} </w:instrText>'))
    run._r.append(parse_xml(rf'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>'))
    run._r.append(parse_xml(rf'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>'))


def add_section_heading(doc: Document, title: str, page_break_before: bool = False) -> None:
    if page_break_before:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    p._p.get_or_add_pPr().append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="4" w:color="{HEX_NAVY}"/></w:pBdr>'
        )
    )
    run = p.add_run(title)
    run.font.name = "Calibri"
    run.font.size = Pt(15)
    run.font.bold = True
    run.font.color.rgb = NAVY


def add_compact_suite_table(doc: Document, suite: dict) -> None:
    chain_lines = [
        f"Step {i}: {tc_id} — {TC_BY_ID[tc_id]['title']}"
        for i, tc_id in enumerate(suite["sequence"], start=1)
    ]
    rows_spec = [
        ("Test Suite", f"{suite['id']}: {suite['name']}"),
        ("Objective", suite["objective"]),
        ("Entry / Exit State", f"Entry: {suite['entry_state']}\nExit: {suite['exit_state']}"),
        ("Dependency Chain", " -> ".join(suite["sequence"])),
        ("Ordered Test Cases", "\n".join(chain_lines)),
        ("Stop-on-Failure Rule", suite["dependency_rule"]),
    ]

    table = doc.add_table(rows=len(rows_spec), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    for idx, (label, content) in enumerate(rows_spec):
        row = table.rows[idx]
        prevent_row_split(row)
        c_lbl, c_val = row.cells[0], row.cells[1]
        c_lbl.width = Inches(1.55)
        c_val.width = Inches(5.45)
        c_lbl.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        c_val.vertical_alignment = WD_ALIGN_VERTICAL.TOP

        if idx == 0:
            set_cell_shading(c_lbl, HEX_NAVY)
            set_cell_shading(c_val, HEX_NAVY)
            set_cell_margins(c_lbl, top=80, bottom=80, left=105, right=105)
            set_cell_margins(c_val, top=80, bottom=80, left=105, right=105)
        else:
            set_cell_shading(c_lbl, HEX_LABEL_BG)
            set_cell_margins(c_lbl, top=65, bottom=65, left=105, right=105)
            set_cell_margins(c_val, top=65, bottom=65, left=105, right=105)

        pl = c_lbl.paragraphs[0]
        pl.paragraph_format.space_after = Pt(0)
        rl = pl.add_run(label)
        rl.font.name = "Calibri"
        rl.font.size = Pt(9.3)
        rl.font.bold = True
        rl.font.color.rgb = WHITE if idx == 0 else NAVY

        lines = content.split("\n")
        for l_i, line in enumerate(lines):
            pv = c_val.paragraphs[0] if l_i == 0 else c_val.add_paragraph()
            pv.paragraph_format.space_before = Pt(0)
            pv.paragraph_format.space_after = Pt(2 if l_i < len(lines) - 1 else 0)
            pv.paragraph_format.line_spacing = 1.12
            rv = pv.add_run(line)
            rv.font.name = "Calibri"
            rv.font.size = Pt(9.6 if idx == 0 else 9.1)
            rv.font.bold = idx in (0, 3)
            rv.font.color.rgb = WHITE if idx == 0 else (NAVY if idx == 3 else DARK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(10)


def build_docx() -> None:
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
        section.different_first_page_header_footer = True

        hp = section.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run("Gadgets Store — Software Test Suites Specification (TS-01 to TS-05)")
        hr.font.name = "Calibri"
        hr.font.size = Pt(8.5)
        hr.font.color.rgb = MUTED

        fp = section.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        for piece, field in (("Page ", None), ("", "PAGE"), (" of ", None), ("", "NUMPAGES")):
            r = fp.add_run(piece)
            r.font.name = "Calibri"
            r.font.size = Pt(8.5)
            r.font.color.rgb = MUTED
            if field:
                add_field(r, field)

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

    pk = doc.add_paragraph()
    pk.paragraph_format.space_after = Pt(6)
    rk = pk.add_run("QUALITY ASSURANCE DOCUMENTATION")
    rk.font.name = "Calibri"
    rk.font.size = Pt(11)
    rk.font.bold = True
    rk.font.color.rgb = CORAL

    pt = doc.add_paragraph()
    pt.paragraph_format.space_after = Pt(8)
    rt = pt.add_run("Software Test Suites Specification")
    rt.font.name = "Calibri"
    rt.font.size = Pt(30)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    ps = doc.add_paragraph()
    ps.paragraph_format.space_after = Pt(4)
    rs = ps.add_run("Gadgets Store — Mini E-Commerce Storefront")
    rs.font.name = "Calibri"
    rs.font.size = Pt(16)
    rs.font.color.rgb = DARK

    pv = doc.add_paragraph()
    pv.paragraph_format.space_after = Pt(28)
    rv = pv.add_run("Version 1.0  |  5 Dependent End-to-End Test Suites (TS-01 – TS-05)")
    rv.font.name = "Calibri"
    rv.font.size = Pt(10.5)
    rv.font.color.rgb = MUTED

    ptl = doc.add_paragraph()
    ptl.paragraph_format.space_after = Pt(6)
    rtl = ptl.add_run("Project Team")
    rtl.font.name = "Calibri"
    rtl.font.size = Pt(12)
    rtl.font.bold = True
    rtl.font.color.rgb = NAVY

    team_table = doc.add_table(rows=4, cols=3)
    team_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    team_table.autofit = False
    set_table_borders(team_table)
    widths = [2.4, 1.5, 3.1]
    repeat_header_row(team_table.rows[0])
    for i, h in enumerate(["Team Member", "Roll Number", "Assigned Role"]):
        cell = team_table.rows[0].cells[i]
        cell.width = Inches(widths[i])
        set_cell_shading(cell, HEX_NAVY)
        set_cell_margins(cell, top=85, bottom=85, left=100, right=100)
        p = cell.paragraphs[0]
        if i == 1:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for r_idx, r_data in enumerate(
        [
            ["Danish Ahmed", "24K-3025", "Test Lead"],
            ["Mohammad Shahzaib", "23I-3087", "Test Designer (Document Author)"],
            ["Abdul Rafay Tariq", "24K-3061", "Test Executor"],
        ]
    ):
        row = team_table.rows[r_idx + 1]
        prevent_row_split(row)
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = Inches(widths[c_idx])
            if r_idx % 2 == 1:
                set_cell_shading(cell, HEX_ZEBRA)
            set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
            p = cell.paragraphs[0]
            if c_idx == 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(10)
            r.font.bold = c_idx == 0
            r.font.color.rgb = DARK

    # ==================== SECTION 1: OVERVIEW ====================
    add_section_heading(doc, "1. Test Suites Overview", page_break_before=True)
    p_desc = doc.add_paragraph()
    p_desc.paragraph_format.space_after = Pt(8)
    rd = p_desc.add_run(
        "Each Test Suite below chains related test cases from 02_Test_Cases.docx into an ordered end-to-end user workflow where every test case depends on the successful outcome of the preceding step."
    )
    rd.font.name = "Calibri"
    rd.font.size = Pt(10)
    rd.font.color.rgb = DARK

    ov = doc.add_table(rows=1 + len(TEST_SUITES_DATA), cols=4)
    ov.alignment = WD_TABLE_ALIGNMENT.CENTER
    ov.autofit = False
    set_table_borders(ov)
    ov_w = [0.7, 2.0, 0.85, 3.45]
    repeat_header_row(ov.rows[0])
    for i, h in enumerate(["Suite", "Suite Name", "Steps", "Dependent Test Case Chain"]):
        cell = ov.rows[0].cells[i]
        cell.width = Inches(ov_w[i])
        set_cell_shading(cell, HEX_NAVY)
        set_cell_margins(cell, top=80, bottom=80, left=90, right=90)
        p = cell.paragraphs[0]
        if i in (0, 2):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(9)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for idx, s in enumerate(TEST_SUITES_DATA):
        row = ov.rows[idx + 1]
        prevent_row_split(row)
        vals = [s["id"], s["name"], f"{len(s['sequence'])} cases", " -> ".join(s["sequence"])]
        for c_idx, val in enumerate(vals):
            cell = row.cells[c_idx]
            cell.width = Inches(ov_w[c_idx])
            if idx % 2 == 1:
                set_cell_shading(cell, HEX_ZEBRA)
            set_cell_margins(cell, top=65, bottom=65, left=90, right=90)
            p = cell.paragraphs[0]
            if c_idx in (0, 2):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(8.8)
            r.font.bold = c_idx == 0
            r.font.color.rgb = DARK

    # ==================== SECTION 2: COMPACT SUITE DEFINITIONS ====================
    add_section_heading(doc, "2. Dependent Test Suite Specifications (TS-01 – TS-05)")
    for suite in TEST_SUITES_DATA:
        add_compact_suite_table(doc, suite)

    DOCX_OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOCX_OUT))
    print(f"Generated DOCX: {DOCX_OUT} ({DOCX_OUT.stat().st_size:,} bytes)")


def build_markdown() -> None:
    lines: list[str] = [
        "# Software Test Suites Specification",
        "",
        "**Project:** Gadgets Store — Mini E-Commerce Storefront  ",
        "**Document Version:** 1.0  ",
        "**Scope:** 5 Dependent End-to-End Test Suites (`TS-01` – `TS-05`)  ",
        "",
        "| Team Member | Roll Number | Assigned Role |",
        "| :--- | :---: | :--- |",
        "| Danish Ahmed | 24K-3025 | Test Lead |",
        "| Mohammad Shahzaib | 23I-3087 | Test Designer (Document Author) |",
        "| Abdul Rafay Tariq | 24K-3061 | Test Executor |",
        "",
        "---",
        "",
        "## 1. Test Suites Overview",
        "",
        "| Suite ID | Suite Name | Cases | Dependent Test Case Chain |",
        "| :---: | :--- | :---: | :--- |",
    ]
    for s in TEST_SUITES_DATA:
        lines.append(f"| **{s['id']}** | {s['name']} | {len(s['sequence'])} | `{' → '.join(s['sequence'])}` |")

    lines.extend(["", "---", "", "## 2. Dependent Test Suite Specifications (`TS-01` – `TS-05`)", ""])
    for s in TEST_SUITES_DATA:
        ordered = "<br>".join(
            f"{i}. **{tc_id}**: {TC_BY_ID[tc_id]['title']}"
            for i, tc_id in enumerate(s["sequence"], start=1)
        )
        lines.extend(
            [
                "| Field | Details |",
                "| :--- | :--- |",
                f"| **Test Suite** | **{s['id']}: {s['name']}** |",
                f"| **Objective** | {s['objective']} |",
                f"| **Entry / Exit State** | **Entry:** {s['entry_state']}<br>**Exit:** {s['exit_state']} |",
                f"| **Dependency Chain** | `{' → '.join(s['sequence'])}` |",
                f"| **Ordered Test Cases** | {ordered} |",
                f"| **Stop-on-Failure Rule** | {s['dependency_rule']} |",
                "",
            ]
        )

    MD_OUT.parent.mkdir(parents=True, exist_ok=True)
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated MD  : {MD_OUT} ({MD_OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_docx()
    build_markdown()
