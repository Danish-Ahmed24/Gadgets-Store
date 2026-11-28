"""Generate Deliverable 2: Software Test Cases Specification (docs/sqe/02_Test_Cases.docx & .md)."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

from scripts.sqe_catalog_data import FUNCTIONAL_REQUIREMENTS, TEST_CASES_DATA

ROOT = Path(__file__).resolve().parent.parent
DOCX_OUT = ROOT / "docs" / "sqe" / "02_Test_Cases.docx"
MD_OUT = ROOT / "docs" / "sqe" / "02_Test_Cases.md"

NAVY = RGBColor(0x23, 0x3C, 0x6B)
DARK = RGBColor(0x12, 0x12, 0x12)
MUTED = RGBColor(0x5B, 0x64, 0x74)
CORAL = RGBColor(0xF1, 0x53, 0x53)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

HEX_NAVY = "233C6B"
HEX_LABEL_BG = "EEF2F9"
HEX_ZEBRA = "F4F6FA"
HEX_BORDER = "C7D0DF"


def set_cell_shading(cell, fill_hex: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_pr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top: int = 75, bottom: int = 75, left: int = 110, right: int = 110) -> None:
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
    tbl_pr.append(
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


def add_tc_card_table(doc: Document, tc: dict) -> None:
    """Render a crisp 6-row concrete test case table matching the course template."""
    rows_spec = [
        ("Name", f"{tc['id']}: {tc['title']}"),
        ("Requirement", tc["requirement"]),
        ("Preconditions", tc["preconditions"]),
        ("Test Data", tc["test_data"]),
        ("Steps", "\n".join(f"{i}. {step}" for i, step in enumerate(tc["steps"], start=1))),
        ("Expected results", "\n".join(f"{i}. {exp}" for i, exp in enumerate(tc["expected_results"], start=1))),
    ]

    table = doc.add_table(rows=len(rows_spec), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    for idx, (label, content) in enumerate(rows_spec):
        row = table.rows[idx]
        prevent_row_split(row)

        c_lbl = row.cells[0]
        c_val = row.cells[1]
        c_lbl.width = Inches(1.45)
        c_val.width = Inches(5.55)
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

        p_l = c_lbl.paragraphs[0]
        p_l.paragraph_format.space_before = Pt(0)
        p_l.paragraph_format.space_after = Pt(0)
        rl = p_l.add_run(label)
        rl.font.name = "Calibri"
        rl.font.size = Pt(9.3)
        rl.font.bold = True
        rl.font.color.rgb = WHITE if idx == 0 else NAVY

        lines = content.split("\n")
        for line_idx, line in enumerate(lines):
            p_v = c_val.paragraphs[0] if line_idx == 0 else c_val.add_paragraph()
            p_v.paragraph_format.space_before = Pt(0)
            p_v.paragraph_format.space_after = Pt(2 if line_idx < len(lines) - 1 else 0)
            p_v.paragraph_format.line_spacing = 1.12
            rv = p_v.add_run(line)
            rv.font.name = "Calibri"
            rv.font.size = Pt(9.5 if idx == 0 else 9.2)
            rv.font.bold = idx == 0
            rv.font.color.rgb = WHITE if idx == 0 else DARK

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(8)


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
        hr = hp.add_run("Gadgets Store — Software Test Cases Specification (TC-01 to TC-40)")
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
    rt = pt.add_run("Software Test Cases Specification")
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
    rv = pv.add_run("Version 1.0  |  40 Detailed Test Cases (TC-01 – TC-40)  |  19 Functional Requirements (FR-1 – FR-19)")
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
    team_headers = ["Team Member", "Roll Number", "Assigned Role"]
    team_rows = [
        ["Danish Ahmed", "24K-3025", "Test Lead"],
        ["Mohammad Shahzaib", "23I-3087", "Test Designer (Document Author)"],
        ["Abdul Rafay Tariq", "24K-3061", "Test Executor"],
    ]
    widths = [2.4, 1.5, 3.1]
    repeat_header_row(team_table.rows[0])
    for i, h in enumerate(team_headers):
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
    for r_idx, r_data in enumerate(team_rows):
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

    # ==================== SECTION 1: FR QUICK REFERENCE ====================
    add_section_heading(doc, "1. Functional Requirements Quick-Reference (FR-1 – FR-19)", page_break_before=True)
    p_intro = doc.add_paragraph()
    p_intro.paragraph_format.space_after = Pt(6)
    ri = p_intro.add_run(
        "Each test case below traces directly to specific Functional Requirements and acceptance bullets listed in this reference table."
    )
    ri.font.name = "Calibri"
    ri.font.size = Pt(10)
    ri.font.color.rgb = DARK

    fr_table = doc.add_table(rows=1 + len(FUNCTIONAL_REQUIREMENTS), cols=4)
    fr_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    fr_table.autofit = False
    set_table_borders(fr_table)
    fr_widths = [0.65, 1.15, 1.45, 3.75]
    fr_headers = ["FR ID", "Module", "Requirement", "Acceptance Rules (Bullets)"]
    repeat_header_row(fr_table.rows[0])
    for i, h in enumerate(fr_headers):
        cell = fr_table.rows[0].cells[i]
        cell.width = Inches(fr_widths[i])
        set_cell_shading(cell, HEX_NAVY)
        set_cell_margins(cell, top=80, bottom=80, left=90, right=90)
        p = cell.paragraphs[0]
        if i == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(8.8)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for idx, fr in enumerate(FUNCTIONAL_REQUIREMENTS):
        row = fr_table.rows[idx + 1]
        prevent_row_split(row)
        vals = [fr["id"], fr["module"], fr["title"], "\n".join(fr["bullets"])]
        for c_idx, val in enumerate(vals):
            cell = row.cells[c_idx]
            cell.width = Inches(fr_widths[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            if idx % 2 == 1:
                set_cell_shading(cell, HEX_ZEBRA)
            set_cell_margins(cell, top=55, bottom=55, left=90, right=90)
            lines = val.split("\n")
            for l_i, line in enumerate(lines):
                p = cell.paragraphs[0] if l_i == 0 else cell.add_paragraph()
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(1.5 if l_i < len(lines) - 1 else 0)
                p.paragraph_format.line_spacing = 1.08
                if c_idx == 0:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(line)
                r.font.name = "Calibri"
                r.font.size = Pt(8.4)
                r.font.bold = c_idx in (0, 2)
                r.font.color.rgb = DARK

    # ==================== SECTIONS 2-6: TEST CASES BY MODULE ====================
    modules_order = [
        ("2. Module 1 — Authentication (TC-01 – TC-08)", "Authentication"),
        ("3. Module 2 — Product Catalog, Search & Filter (TC-09 – TC-17)", "Product Catalog"),
        ("4. Module 3 — Shopping Cart (TC-18 – TC-25)", "Shopping Cart"),
        ("5. Module 4 — Promo Code Engine (TC-26 – TC-31)", "Promo Engine"),
        ("6. Module 5 — Checkout & Order Confirmation (TC-32 – TC-40)", "Checkout & Orders"),
    ]

    for heading, mod_key in modules_order:
        add_section_heading(doc, heading, page_break_before=True)
        mod_cases = [tc for tc in TEST_CASES_DATA if tc["module"] == mod_key]
        for tc in mod_cases:
            add_tc_card_table(doc, tc)

    DOCX_OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOCX_OUT))
    print(f"Generated DOCX: {DOCX_OUT} ({DOCX_OUT.stat().st_size:,} bytes)")


def build_markdown() -> None:
    lines: list[str] = [
        "# Software Test Cases Specification",
        "",
        "**Project:** Gadgets Store — Mini E-Commerce Storefront  ",
        "**Document Version:** 1.0  ",
        "**Scope:** 40 Detailed Test Cases (`TC-01` – `TC-40`) mapped to `FR-1` – `FR-19`  ",
        "",
        "| Team Member | Roll Number | Assigned Role |",
        "| :--- | :---: | :--- |",
        "| Danish Ahmed | 24K-3025 | Test Lead |",
        "| Mohammad Shahzaib | 23I-3087 | Test Designer (Document Author) |",
        "| Abdul Rafay Tariq | 24K-3061 | Test Executor |",
        "",
        "---",
        "",
        "## 1. Functional Requirements Quick-Reference (`FR-1` – `FR-19`)",
        "",
        "| FR ID | Module | Requirement | Acceptance Rules |",
        "| :---: | :--- | :--- | :--- |",
    ]
    for fr in FUNCTIONAL_REQUIREMENTS:
        bullets_html = "<br>".join(fr["bullets"])
        lines.append(f"| **{fr['id']}** | {fr['module']} | {fr['title']} | {bullets_html} |")

    modules_order = [
        ("2. Module 1 — Authentication (`TC-01` – `TC-08`)", "Authentication"),
        ("3. Module 2 — Product Catalog, Search & Filter (`TC-09` – `TC-17`)", "Product Catalog"),
        ("4. Module 3 — Shopping Cart (`TC-18` – `TC-25`)", "Shopping Cart"),
        ("5. Module 4 — Promo Code Engine (`TC-26` – `TC-31`)", "Promo Engine"),
        ("6. Module 5 — Checkout & Order Confirmation (`TC-32` – `TC-40`)", "Checkout & Orders"),
    ]

    for heading, mod_key in modules_order:
        lines.extend(["", "---", "", f"## {heading}", ""])
        for tc in [t for t in TEST_CASES_DATA if t["module"] == mod_key]:
            steps_html = "<br>".join(f"{i}. {s}" for i, s in enumerate(tc["steps"], start=1))
            exp_html = "<br>".join(f"{i}. {e}" for i, e in enumerate(tc["expected_results"], start=1))
            lines.extend(
                [
                    "| Field | Details |",
                    "| :--- | :--- |",
                    f"| **Name** | **{tc['id']}: {tc['title']}** |",
                    f"| **Requirement** | {tc['requirement']} |",
                    f"| **Preconditions** | {tc['preconditions']} |",
                    f"| **Test Data** | {tc['test_data']} |",
                    f"| **Steps** | {steps_html} |",
                    f"| **Expected results** | {exp_html} |",
                    "",
                ]
            )

    MD_OUT.parent.mkdir(parents=True, exist_ok=True)
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated MD  : {MD_OUT} ({MD_OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_docx()
    build_markdown()
