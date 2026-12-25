"""Build the Topic 8 Technical Report (Report.docx) for ENSCS.

Style: clean, traditional university report written in Microsoft Word,
using the official bilingual NSCS header banner (nscs_header.png).
All table, column, trigger, role, query, and test details match the actual
repository SQL files:
  - 01_akeb_abdelKarim_db/sql/schema.sql
  - 01_akeb_abdelKarim_db/sql/security_roles.sql
  - 03_kred_abdeRrahim_data_report/sql/seed.sql
  - 03_kred_abdeRrahim_data_report/sql/queries.sql
  - 03_kred_abdeRrahim_data_report/sql/verify_constraints.sql
"""

from datetime import datetime
from pathlib import Path
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

# ---------------------------------------------------------------------------
# File paths (works from repo or copied folder)
# ---------------------------------------------------------------------------
REPORT_DIR = Path(__file__).resolve().parent
REPO_ROOT = REPORT_DIR.parent.parent
NSCS_HEADER = REPORT_DIR / "nscs_header.png"
SHOTS_DIR = REPORT_DIR / "screenshots"
SHOT_UNIQUE = SHOTS_DIR / "psql_partial_unique_index.png"
SHOT_QUERIES = SHOTS_DIR / "psql_analytical_queries.png"
SHOT_RBAC = SHOTS_DIR / "psql_rbac_denied.png"
SHOT_GUI_LOGIN = SHOTS_DIR / "gui_01_login.png"
SHOT_GUI_DASHBOARD = SHOTS_DIR / "gui_02_dashboard.png"
SHOT_GUI_STUDENTS = SHOTS_DIR / "gui_03_students.png"
SHOT_GUI_COMPANIES = SHOTS_DIR / "gui_04_companies.png"
SHOT_GUI_OFFERS = SHOTS_DIR / "gui_05_offers.png"
SHOT_GUI_APPLICATIONS = SHOTS_DIR / "gui_06_applications.png"
SHOT_GUI_INTERNSHIPS = SHOTS_DIR / "gui_07_internships.png"
SHOT_GUI_EVALUATIONS = SHOTS_DIR / "gui_08_evaluations.png"
ER_DIAGRAM = REPO_ROOT / "01_akeb_abdelKarim_db" / "diagrams" / "er_diagram.png"
REL_DIAGRAM = REPO_ROOT / "01_akeb_abdelKarim_db" / "diagrams" / "relational_schema.png"
OUTPUT_DOCX = REPORT_DIR / "Report.docx"

# ---------------------------------------------------------------------------
# Restrained palette matched to the NSCS logo (charcoal, muted red, neutral gray)
# ---------------------------------------------------------------------------
CHARCOAL = "333333"
DARK_TEXT = "1F1F1F"
GRAY_TEXT = "595959"
ACCENT_RED = "B71C1C"
HDR_BG = "E8E8E8"
ZEBRA_BG = "F9F9F9"
GRID_COLOR = "BFBFBF"
BOX_BG = "F5F5F5"
BOX_BORDER = "8C8C8C"
CODE_BG = "F4F4F4"

RGB_CHARCOAL = RGBColor(0x33, 0x33, 0x33)
RGB_DARK = RGBColor(0x1F, 0x1F, 0x1F)
RGB_GRAY = RGBColor(0x59, 0x59, 0x59)
RGB_RED = RGBColor(0xB7, 0x1C, 0x1C)
RGB_BLACK = RGBColor(0x00, 0x00, 0x00)

FONT_BODY = "Times New Roman"
FONT_MONO = "Consolas"


# ---------------------------------------------------------------------------
# Small XML helpers
# ---------------------------------------------------------------------------
def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=60, bottom=60, left=95, right=95) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, color=BOX_BORDER, sz="6", val="single", sides=("top", "bottom", "left", "right")) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcBorders")):
        tcPr.remove(old)
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "bottom", "left", "right"):
        el = OxmlElement(f"w:{side}")
        if side in sides:
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), sz)
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        else:
            el.set(qn("w:val"), "none")
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_grid_borders(table, color=GRID_COLOR, outer_color=CHARCOAL, sz="4") -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{outer_color}"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{outer_color}"/>'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(tblBorders)


def set_row_cant_split(row) -> None:
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def set_row_header(row) -> None:
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


def set_col_widths(table, widths_cm: list[float]) -> None:
    table.autofit = False
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(old)
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))

    total_dxa = sum(int(w * 566.929) for w in widths_cm)
    for old in tblPr.findall(qn("w:tblW")):
        tblPr.remove(old)
    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>'))

    tblGrid = table._tbl.tblGrid
    if tblGrid is not None:
        for child in list(tblGrid):
            tblGrid.remove(child)
        for w in widths_cm:
            gc = OxmlElement("w:gridCol")
            gc.set(qn("w:w"), str(int(w * 566.929)))
            tblGrid.append(gc)

    for row in table.rows:
        for idx, w in enumerate(widths_cm):
            tcPr = row.cells[idx]._tc.get_or_add_tcPr()
            for old in tcPr.findall(qn("w:tcW")):
                tcPr.remove(old)
            tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(w * 566.929)}" w:type="dxa"/>'))


def add_bottom_rule(paragraph, color=CHARCOAL, sz="6") -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="3" w:color="{color}"/>'
        f'</w:pBdr>'
    ))


def add_page_number_field(paragraph) -> None:
    fld = parse_xml(
        f'<w:fldSimple {nsdecls("w")} w:instr="PAGE">'
        f'  <w:r><w:rPr><w:rFonts w:ascii="{FONT_BODY}" w:hAnsi="{FONT_BODY}"/>'
        f'  <w:sz w:val="18"/><w:color w:val="000000"/></w:rPr><w:t>1</w:t></w:r>'
        f'</w:fldSimple>'
    )
    paragraph._p.append(fld)

    r_sep = paragraph.add_run("/")
    r_sep.font.name = FONT_BODY
    r_sep.font.size = Pt(9)
    r_sep.font.color.rgb = RGB_BLACK

    fld2 = parse_xml(
        f'<w:fldSimple {nsdecls("w")} w:instr="NUMPAGES">'
        f'  <w:r><w:rPr><w:rFonts w:ascii="{FONT_BODY}" w:hAnsi="{FONT_BODY}"/>'
        f'  <w:sz w:val="18"/><w:color w:val="000000"/></w:rPr><w:t>10</w:t></w:r>'
        f'</w:fldSimple>'
    )
    paragraph._p.append(fld2)


# ---------------------------------------------------------------------------
# Document element helpers
# ---------------------------------------------------------------------------
def add_heading_1(doc: Document, number: str, title: str, page_break=False, space_before=10) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = page_break
    r_num = p.add_run(f"{number}  ")
    r_num.font.name = FONT_BODY
    r_num.font.size = Pt(13.5)
    r_num.font.bold = True
    r_num.font.color.rgb = RGB_BLACK
    r_t = p.add_run(title)
    r_t.font.name = FONT_BODY
    r_t.font.size = Pt(13.5)
    r_t.font.bold = True
    r_t.font.color.rgb = RGB_BLACK
    add_bottom_rule(p, color=CHARCOAL, sz="6")


def add_heading_2(doc: Document, title: str, space_before=7) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    r.font.name = FONT_BODY
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = RGB_CHARCOAL


def add_para(doc: Document, text: str, space_after=4.5, size=10.0, justify=True, italic=False) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    r.font.name = FONT_BODY
    r.font.size = Pt(size)
    r.font.italic = italic
    r.font.color.rgb = RGB_DARK


def add_item(doc: Document, text: str, lead: str = "", size=9.6) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.first_line_indent = Cm(-0.3)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2.5)
    p.paragraph_format.line_spacing = 1.13
    rb = p.add_run("-  ")
    rb.font.name = FONT_BODY
    rb.font.size = Pt(size)
    rb.font.color.rgb = RGB_CHARCOAL
    if lead:
        rl = p.add_run(lead)
        rl.font.name = FONT_BODY
        rl.font.size = Pt(size)
        rl.font.bold = True
        rl.font.color.rgb = RGB_BLACK
    rt = p.add_run(text)
    rt.font.name = FONT_BODY
    rt.font.size = Pt(size)
    rt.font.color.rgb = RGB_DARK


def add_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    widths_cm: list[float],
    font_size=8.6,
    mono_cols: set[int] | None = None,
    center_cols: set[int] | None = None,
    space_after=4,
    pad_v=42,
) -> None:
    mono_cols = mono_cols or set()
    center_cols = center_cols or set()
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_grid_borders(table)

    hdr_row = table.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        set_cell_shading(cell, HDR_BG)
        set_cell_margins(cell, top=pad_v + 10, bottom=pad_v + 10, left=85, right=85)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i in center_cols else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h)
        r.font.name = FONT_BODY
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = RGB_BLACK

    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx + 1]
        set_row_cant_split(row)
        bg = ZEBRA_BG if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=pad_v, bottom=pad_v, left=85, right=85)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = FONT_MONO if c_idx in mono_cols else FONT_BODY
            r.font.size = Pt(font_size - 0.6 if c_idx in mono_cols else font_size)
            r.font.color.rgb = RGB_DARK

    set_col_widths(table, widths_cm)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(space_after)


def add_code_box(doc: Document, text: str, width_cm=17.0) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, CODE_BG)
    set_cell_borders(cell, color=CHARCOAL, sz="4", val="single")
    set_cell_margins(cell, top=80, bottom=80, left=130, right=130)
    set_row_cant_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(text.strip("\n"))
    r.font.name = FONT_MONO
    r.font.size = Pt(7.6)
    r.font.color.rgb = RGB_DARK

    set_col_widths(tbl, [width_cm])
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_placeholder(doc: Document, label: str, note: str = "", height_cm=2.7, width_cm=17.0) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, BOX_BG)
    set_cell_borders(cell, color=BOX_BORDER, sz="6", val="single")
    set_cell_margins(cell, top=110, bottom=110, left=150, right=150)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:trHeight {nsdecls("w")} w:val="{int(height_cm * 566.929)}" w:hRule="atLeast"/>'))
    set_row_cant_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2 if note else 0)
    r = p.add_run(label)
    r.font.name = FONT_MONO
    r.font.size = Pt(8.2)
    r.font.bold = True
    r.font.color.rgb = RGB_CHARCOAL

    if note:
        p2 = cell.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_after = Pt(0)
        rn = p2.add_run(note)
        rn.font.name = FONT_BODY
        rn.font.size = Pt(8.5)
        rn.font.italic = True
        rn.font.color.rgb = RGB_GRAY

    set_col_widths(tbl, [width_cm])
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_image(doc: Document, path: Path, max_w_cm: float, max_h_cm: float, caption: str = "") -> None:
    if not path.exists():
        add_placeholder(doc, f"[INSERT IMAGE: {path.name}]", caption, height_cm=4.5)
        return
    with Image.open(path) as im:
        w_px, h_px = im.size
    ratio = w_px / h_px
    w_cm = max_w_cm
    h_cm = w_cm / ratio
    if h_cm > max_h_cm:
        h_cm = max_h_cm
        w_cm = h_cm * ratio

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2 if caption else 4)
    p.paragraph_format.keep_with_next = bool(caption)
    p.add_run().add_picture(str(path), width=Cm(w_cm))

    if caption:
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.paragraph_format.space_before = Pt(0)
        cp.paragraph_format.space_after = Pt(5)
        rc = cp.add_run(caption)
        rc.font.name = FONT_BODY
        rc.font.size = Pt(8.8)
        rc.font.italic = True
        rc.font.color.rgb = RGB_GRAY


# ---------------------------------------------------------------------------
# Build Report
# ---------------------------------------------------------------------------
def build_report() -> None:
    doc = Document()
    now = datetime.now()
    props = doc.core_properties
    props.title = "ENSCS Internship Management System - Mini-Project Report (Topic 8)"
    props.subject = "Introduction to Databases - Academic Year 2026/2027"
    props.author = "Kred Abderrahim"
    props.last_modified_by = "Kred Abderrahim"
    props.keywords = "PostgreSQL, Tkinter, ENSCS, Topic 8"
    props.category = "Mini-Project Report"
    props.comments = ""
    props.revision = 2
    props.created = now
    props.modified = now

    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.45)
    section.bottom_margin = Cm(1.4)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(0.65)
    section.footer_distance = Cm(0.65)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = FONT_BODY
    normal.font.size = Pt(10.0)
    normal.font.color.rgb = RGB_DARK

    # No running header (clean pages)
    # Simple footer with black page number (pages 2+)
    ftr = section.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number_field(fp)

    # =======================================================================
    # PAGE 1 — OFFICIAL NSCS COVER PAGE
    # =======================================================================
    if NSCS_HEADER.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(4)
        p_logo.paragraph_format.space_after = Pt(6)
        p_logo.add_run().add_picture(str(NSCS_HEADER), width=Cm(17.2))
    else:
        add_placeholder(doc, "[INSERT OFFICIAL NSCS HEADER LOGO]", height_cm=3.5)

    p_line = doc.add_paragraph()
    p_line.paragraph_format.space_before = Pt(4)
    p_line.paragraph_format.space_after = Pt(42)
    add_bottom_rule(p_line, color=CHARCOAL, sz="8")

    p_mod = doc.add_paragraph()
    p_mod.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mod.paragraph_format.space_after = Pt(4)
    rm = p_mod.add_run("Module: Introduction to Databases")
    rm.font.name = FONT_BODY
    rm.font.size = Pt(13)
    rm.font.bold = True
    rm.font.color.rgb = RGB_CHARCOAL

    p_yr = doc.add_paragraph()
    p_yr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_yr.paragraph_format.space_after = Pt(28)
    ry = p_yr.add_run("Academic Year: 2026 / 2027")
    ry.font.name = FONT_BODY
    ry.font.size = Pt(11.5)
    ry.font.color.rgb = RGB_GRAY

    # Classic black-ruled title block (no color, no table)
    p_top_rule = doc.add_paragraph()
    p_top_rule.paragraph_format.space_before = Pt(4)
    p_top_rule.paragraph_format.space_after = Pt(16)
    add_bottom_rule(p_top_rule, color="000000", sz="14")

    tp1 = doc.add_paragraph()
    tp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp1.paragraph_format.space_after = Pt(6)
    rt1 = tp1.add_run("MINI-PROJECT REPORT  -  TOPIC 8")
    rt1.font.name = FONT_BODY
    rt1.font.size = Pt(11.5)
    rt1.font.bold = True
    rt1.font.color.rgb = RGB_BLACK

    tp2 = doc.add_paragraph()
    tp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp2.paragraph_format.space_after = Pt(6)
    rt2 = tp2.add_run("ENSCS Internship Management System")
    rt2.font.name = FONT_BODY
    rt2.font.size = Pt(22)
    rt2.font.bold = True
    rt2.font.color.rgb = RGB_BLACK

    tp3 = doc.add_paragraph()
    tp3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp3.paragraph_format.space_after = Pt(16)
    rt3 = tp3.add_run("PostgreSQL Database Design, Security, Analytical Queries & Tkinter Application")
    rt3.font.name = FONT_BODY
    rt3.font.size = Pt(11)
    rt3.font.italic = True
    rt3.font.color.rgb = RGB_GRAY

    p_bot_rule = doc.add_paragraph()
    p_bot_rule.paragraph_format.space_before = Pt(0)
    p_bot_rule.paragraph_format.space_after = Pt(42)
    add_bottom_rule(p_bot_rule, color="000000", sz="14")

    # Organized metadata block without tables (aligned via tab stop)
    meta_entries = [
        ("Instructor:", "Dr. ZEBBICHE Khalil"),
        ("Group:", "Group B03"),
        ("Database System:", "PostgreSQL 14+"),
        ("Source Repository:", "github.com/KoussaiCs00110/ENSCS-Internship-Management-System-"),
    ]
    for label, value in meta_entries:
        mp = doc.add_paragraph()
        mp.paragraph_format.left_indent = Cm(0.8)
        mp.paragraph_format.tab_stops.add_tab_stop(Cm(4.7))
        mp.paragraph_format.space_before = Pt(0)
        mp.paragraph_format.space_after = Pt(6)
        rl = mp.add_run(label)
        rl.font.name = FONT_BODY
        rl.font.size = Pt(10.5)
        rl.font.bold = True
        rl.font.color.rgb = RGB_BLACK
        rv = mp.add_run(f"\t{value}")
        rv.font.name = FONT_BODY
        rv.font.size = Pt(10.5)
        rv.font.color.rgb = RGB_DARK

    p_mid_rule = doc.add_paragraph()
    p_mid_rule.paragraph_format.left_indent = Cm(0.8)
    p_mid_rule.paragraph_format.right_indent = Cm(0.8)
    p_mid_rule.paragraph_format.space_before = Pt(10)
    p_mid_rule.paragraph_format.space_after = Pt(16)
    add_bottom_rule(p_mid_rule, color=GRID_COLOR, sz="4")

    # Organized "Prepared by:" block without tables
    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.left_indent = Cm(0.8)
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(8)
    rs = p_sub.add_run("Prepared by:")
    rs.font.name = FONT_BODY
    rs.font.size = Pt(11)
    rs.font.bold = True
    rs.font.color.rgb = RGB_BLACK

    members = [
        ("Kred Abderrahim", "seed.sql, queries.sql, verify_constraints.sql, schema.sql, Report.docx"),
        ("Akeb Abdelkarim", "ER & relational diagrams, triggers, security_roles.sql"),
        ("Belouadah Saad Eddine Koussai", "Tkinter desktop GUI, psycopg2 backend, bcrypt login"),
    ]
    for who, work in members:
        mp = doc.add_paragraph()
        mp.paragraph_format.left_indent = Cm(1.4)
        mp.paragraph_format.first_line_indent = Cm(-0.35)
        mp.paragraph_format.space_before = Pt(0)
        mp.paragraph_format.space_after = Pt(6)
        mp.paragraph_format.line_spacing = 1.15
        rb = mp.add_run("-  ")
        rb.font.name = FONT_BODY
        rb.font.size = Pt(10)
        rb.font.color.rgb = RGB_BLACK
        rw = mp.add_run(who + ":  ")
        rw.font.name = FONT_BODY
        rw.font.size = Pt(10)
        rw.font.bold = True
        rw.font.color.rgb = RGB_BLACK
        rk = mp.add_run(work)
        rk.font.name = FONT_BODY
        rk.font.size = Pt(9.8)
        rk.font.color.rgb = RGB_DARK

    # =======================================================================
    # PAGE 2 — 1. PROBLEM ANALYSIS & 2. CONCEPTUAL DESIGN
    # =======================================================================
    add_heading_1(doc, "1.", "Problem Analysis and Objectives", page_break=True, space_before=0)
    add_para(
        doc,
        "Tracking student internships in spreadsheets breaks down quickly. Once dozens of students apply "
        "to different companies at the same time, flat files cannot stop duplicate applications, block a "
        "student from holding two active placements, or reject an invalid grade such as 25/20. For Topic 8, "
        "our team replaced manual spreadsheets with a normalized PostgreSQL database wired to a Python "
        "Tkinter desktop client for the ENSCS internship office."
    )

    add_heading_2(doc, "1.1 Project Objectives", space_before=5)
    add_item(doc, "Organize administrators, students, companies, offers, applications, internships, and evaluations into 7 Third Normal Form (3NF) tables.")
    add_item(doc, "Enforce business rules inside PostgreSQL so a second ACTIVE or VALIDATED placement per student is blocked even if someone bypasses the UI.")
    add_item(doc, "Seed realistic Algerian and cybersecurity data (5 admins, 20 students, 16 companies, 20 offers, 35 applications, 18 internships, 15 evaluations) alongside 8 analytical queries.")
    add_item(doc, "Protect data with least-privilege database roles, cost-12 bcrypt password hashes, and parameterized %s queries.")
    add_item(doc, "Keep all SQL schema, trigger, and role logic independent of Python so our Semester 2 Java OOP client (JDBC/JavaFX) can reuse the same database unchanged.")

    add_heading_2(doc, "1.2 Choice of Tools", space_before=5)
    add_table(
        doc,
        ["Tool", "Role", "Why we chose it"],
        [
            ["PostgreSQL 14+", "DBMS", "Supports partial unique indexes, PL/pgSQL triggers, IDENTITY keys, FILTER clauses, and proper GRANT/REVOKE role security."],
            ["Python 3.10+ & Tkinter", "Desktop UI", "Already included with Python, easy to run on any student laptop without extra setup, and fast enough to build Login, CRUD forms, and a query viewer."],
            ["psycopg2", "DB Connector", "Standard PostgreSQL library for Python with safe %s parameter binding and clear exception types (e.g. UniqueViolation, RaiseException)."],
            ["bcrypt (cost 12)", "Password Hashing", "Salted adaptive hashing so administrator passwords are never stored in plain text inside the admins table."],
        ],
        [3.6, 2.7, 10.7],
        font_size=8.6,
        pad_v=40,
    )

    add_heading_1(doc, "2.", "Conceptual Design (E-R Diagram)", space_before=9)
    add_para(
        doc,
        "Abdelkarim designed the E-R diagram (shown full page on the next sheet) before writing any DDL. "
        "In that diagram, USER splits disjointly into ADMIN and STUDENT. We mapped them to two separate "
        "tables: admins stores office login credentials, while students holds managed student profiles "
        "without passwords. Both APPLICATION and EVALUATION are weak entities because neither can exist "
        "without its parent."
    )

    add_table(
        doc,
        ["Relationship", "Cardinality", "Short explanation"],
        [
            ["COMPANY publishes OFFER", "1 : N", "A company posts zero or more offers; each offer belongs to one company."],
            ["STUDENT applies to OFFER (APPLICATION)", "M : N", "Students apply to many offers and offers receive many applications. Key: (student_id, offer_id)."],
            ["APPLICATION leads to INTERNSHIP", "1 : 0..1", "An accepted application produces at most one placement via a composite foreign key."],
            ["INTERNSHIP has EVALUATION", "1 : 0..1", "Each non-cancelled internship receives at most one supervisor evaluation."],
            ["USER specialization (ADMIN / STUDENT)", "Disjoint", "Separate admins and students tables keep password hashes isolated from domain records."],
        ],
        [5.6, 2.0, 9.4],
        font_size=8.5,
        center_cols={1},
        pad_v=40,
    )

    add_para(
        doc,
        "Derived attribute: remaining_places appears dashed in Figure 1 because SQL computes it dynamically "
        "as capacity minus accepted applications instead of storing a stale counter in offers.",
        size=9.2,
        italic=True,
    )

    # =======================================================================
    # PAGE 3 — FULL-PAGE E-R DIAGRAM
    # =======================================================================
    p_er = doc.add_paragraph()
    p_er.paragraph_format.page_break_before = True
    p_er.paragraph_format.space_before = Pt(0)
    p_er.paragraph_format.space_after = Pt(4)
    p_er.paragraph_format.keep_with_next = True
    r_er = p_er.add_run("2.1  Entity-Relationship Diagram")
    r_er.font.name = FONT_BODY
    r_er.font.size = Pt(11.5)
    r_er.font.bold = True
    r_er.font.color.rgb = RGB_CHARCOAL

    add_image(
        doc,
        ER_DIAGRAM,
        max_w_cm=16.8,
        max_h_cm=22.4,
        caption="Figure 1: E-R diagram of the ENSCS Internship Management System.",
    )

    # =======================================================================
    # PAGE 4 — 3. LOGICAL DESIGN & 3NF PROOF
    # =======================================================================
    add_heading_1(doc, "3.", "Logical Design and 3NF Normalization", page_break=True, space_before=0)
    add_para(
        doc,
        "Translating the E-R diagram gives 7 relational tables plus one reporting view "
        "(v_internship_evaluations). Below is the relational notation matching schema.sql:"
    )

    add_code_box(
        doc,
        "admins       (admin_id PK, email UNIQUE, password_hash, full_name)\n"
        "students     (student_id PK, email UNIQUE, full_name, program, year)\n"
        "companies    (company_id PK, name UNIQUE, sector, phone, email, address)\n"
        "offers       (offer_id PK, company_id FK->companies, title, description, location, start_date, end_date, capacity, status)\n"
        "applications (student_id PK/FK->students, offer_id PK/FK->offers, motivation, status, applied_date)\n"
        "internships  (internship_id PK, (student_id, offer_id) FK->applications, status, start_date, end_date)\n"
        "evaluations  (internship_id PK/FK->internships, supervisor_name, score, comments, eval_date)\n\n"
        "View: v_internship_evaluations  (joins internships, students, offers, companies, LEFT JOIN evaluations)",
    )

    add_image(
        doc,
        REL_DIAGRAM,
        max_w_cm=15.4,
        max_h_cm=5.7,
        caption="Figure 2: Relational schema diagram.",
    )

    add_heading_2(doc, "3.1 Why Our Schema Is in 3NF", space_before=4)
    add_table(
        doc,
        ["Normal Form", "Check on our 7 tables"],
        [
            [
                "1NF",
                "All columns hold single atomic values. There are no repeating groups or comma-separated lists; "
                "for example, a student applying to several offers creates one row per application.",
            ],
            [
                "2NF",
                "Six tables have a single-column primary key, so partial dependencies cannot occur. The only "
                "composite primary key is applications(student_id, offer_id). Its non-key attributes "
                "(motivation, status, applied_date) depend on the whole pair, not on student_id or offer_id alone. "
                "Student details stay in students and offer details stay in offers.",
            ],
            [
                "3NF",
                "No non-key attribute depends on another non-key attribute. Company details (sector, phone, email, "
                "address) are stored only in companies, not repeated inside offers, avoiding the transitive chain "
                "offer_id -> company_id -> phone. Also, remaining_places is computed in SQL queries rather than "
                "stored, so it can never fall out of sync when an application is accepted.",
            ],
        ],
        [2.6, 14.4],
        font_size=8.6,
        pad_v=46,
    )

    add_heading_2(doc, "3.2 Key Referential Integrity Rules", space_before=4)
    add_item(doc, "internships(student_id, offer_id) references applications(student_id, offer_id), blocking any placement that lacks a matching application.")
    add_item(doc, "evaluations reuses internship_id directly as its PRIMARY KEY, enforcing one evaluation per internship without an extra surrogate ID.")
    add_item(doc, "supervisor_name lives exclusively in evaluations, eliminating cross-table duplication.")

    # =======================================================================
    # PAGE 5 — 4. DATA DICTIONARY (TABLES 1–4)
    # =======================================================================
    add_heading_1(doc, "4.", "Data Dictionary", page_break=True, space_before=0)
    add_para(
        doc,
        "Exact table definitions from schema.sql."
    )

    dd_part1 = [
        ("Table 1: admins (office login accounts)", [
            ["admin_id", "INTEGER", "PK, GENERATED BY DEFAULT AS IDENTITY"],
            ["email", "VARCHAR(150)", "NOT NULL, UNIQUE, CHECK regex (chk_admins_email)"],
            ["password_hash", "VARCHAR(255)", "NOT NULL (bcrypt hash, cost 12)"],
            ["full_name", "VARCHAR(120)", "NOT NULL"],
        ]),
        ("Table 2: students (student records managed by the office)", [
            ["student_id", "INTEGER", "PK, GENERATED BY DEFAULT AS IDENTITY"],
            ["email", "VARCHAR(150)", "NOT NULL, UNIQUE, CHECK regex (chk_students_email)"],
            ["full_name", "VARCHAR(120)", "NOT NULL"],
            ["program", "VARCHAR(100)", "NOT NULL"],
            ["year", "SMALLINT", "NOT NULL, CHECK (year BETWEEN 1 AND 5)  [1=1CP .. 5=3CS]"],
        ]),
        ("Table 3: companies (partner organizations)", [
            ["company_id", "INTEGER", "PK, GENERATED BY DEFAULT AS IDENTITY"],
            ["name", "VARCHAR(150)", "NOT NULL, UNIQUE"],
            ["sector", "VARCHAR(100)", "Nullable"],
            ["phone", "VARCHAR(30)", "Nullable"],
            ["email", "VARCHAR(150)", "Nullable, CHECK (email IS NULL OR regex)"],
            ["address", "VARCHAR(255)", "Nullable"],
        ]),
        ("Table 4: offers (published internship offers)", [
            ["offer_id", "INTEGER", "PK, GENERATED BY DEFAULT AS IDENTITY"],
            ["company_id", "INTEGER", "NOT NULL, FK -> companies(company_id) ON DELETE RESTRICT ON UPDATE CASCADE"],
            ["title", "VARCHAR(150)", "NOT NULL"],
            ["description", "TEXT", "Nullable"],
            ["location", "VARCHAR(150)", "Nullable"],
            ["start_date", "DATE", "NOT NULL"],
            ["end_date", "DATE", "NOT NULL, CHECK (end_date > start_date)"],
            ["capacity", "INTEGER", "NOT NULL, CHECK (capacity > 0)"],
            ["status", "VARCHAR(10)", "NOT NULL, DEFAULT 'OPEN', CHECK (status IN ('OPEN', 'CLOSED'))"],
        ]),
    ]
    for title, rows in dd_part1:
        add_heading_2(doc, title, space_before=6)
        add_table(doc, ["Column", "Type", "Constraints"], rows, [3.4, 3.0, 10.6], font_size=8.4, mono_cols={0, 1}, pad_v=40)

    # =======================================================================
    # PAGE 6 — 4. DATA DICTIONARY (TABLES 5–7 & SEED SUMMARY)
    # =======================================================================
    add_heading_1(doc, "4.", "Data Dictionary (continued)", page_break=True, space_before=0)
    dd_part2 = [
        ("Table 5: applications (weak entity, composite key)", [
            ["student_id", "INTEGER", "PK (1/2), NOT NULL, FK -> students(student_id) ON DELETE CASCADE ON UPDATE CASCADE"],
            ["offer_id", "INTEGER", "PK (2/2), NOT NULL, FK -> offers(offer_id) ON DELETE CASCADE ON UPDATE CASCADE"],
            ["motivation", "TEXT", "Nullable"],
            ["status", "VARCHAR(12)", "NOT NULL, DEFAULT 'PENDING', CHECK (IN 'PENDING','ACCEPTED','REJECTED','WITHDRAWN')"],
            ["applied_date", "DATE", "NOT NULL, DEFAULT CURRENT_DATE"],
        ]),
        ("Table 6: internships (placements + partial unique index)", [
            ["internship_id", "INTEGER", "PK, GENERATED BY DEFAULT AS IDENTITY"],
            ["student_id", "INTEGER", "NOT NULL, composite FK (1/2) -> applications(student_id, offer_id)"],
            ["offer_id", "INTEGER", "NOT NULL, composite FK (2/2) -> applications(student_id, offer_id)"],
            ["status", "VARCHAR(10)", "NOT NULL, DEFAULT 'ACTIVE', CHECK (IN 'ACTIVE','VALIDATED','COMPLETED','CANCELLED')"],
            ["start_date", "DATE", "NOT NULL"],
            ["end_date", "DATE", "NOT NULL, CHECK (end_date > start_date)"],
            ["[unique index]", "PARTIAL INDEX", "uq_one_active_internship_per_student ON (student_id) WHERE status IN ('ACTIVE','VALIDATED')"],
        ]),
        ("Table 7: evaluations (one evaluation per internship)", [
            ["internship_id", "INTEGER", "PK, NOT NULL, FK -> internships(internship_id) ON DELETE CASCADE ON UPDATE CASCADE"],
            ["supervisor_name", "VARCHAR(120)", "NOT NULL"],
            ["score", "NUMERIC(4,2)", "NOT NULL, CHECK (score >= 0 AND score <= 20)"],
            ["comments", "TEXT", "Nullable"],
            ["eval_date", "DATE", "NOT NULL, DEFAULT CURRENT_DATE"],
        ]),
    ]
    for title, rows in dd_part2:
        add_heading_2(doc, title, space_before=4)
        add_table(doc, ["Column", "Type", "Constraints"], rows, [3.4, 3.0, 10.6], font_size=8.2, mono_cols={0, 1}, pad_v=32, space_after=3)

    add_heading_2(doc, "Reporting view: v_internship_evaluations", space_before=4)
    add_para(
        doc,
        "Joins internships, students, offers, companies, and LEFT JOIN evaluations into 15 reporting columns. "
        "Both the GUI and the internship_readonly role query this view without touching admins.",
        size=9.2,
        space_after=3,
    )

    add_table(
        doc,
        ["Seeded table (seed.sql)", "Rows", "Contents"],
        [
            ["admins", "5", "admin1..admin5@enscs.edu.dz (real bcrypt hash for Admin@123)"],
            ["students", "20", "student1..student20@enscs.edu.dz across years 1 to 5 (1CP–3CS)"],
            ["companies", "16", "Algerian and cybersecurity companies in 6 cities (Alger, Oran, Sétif, Béjaïa, BBA, Constantine)"],
            ["offers", "20", "10 CLOSED (past 2026 sessions) and 10 OPEN (upcoming with free slots)"],
            ["applications", "35", "18 ACCEPTED, 5 PENDING, 7 REJECTED, 5 WITHDRAWN"],
            ["internships", "18", "10 COMPLETED, 5 VALIDATED, 2 ACTIVE, 1 CANCELLED"],
            ["evaluations", "15", "Non-cancelled COMPLETED/VALIDATED internships; scores 12.33 to 17.83 (avg 15.37)"],
        ],
        [5.6, 1.5, 9.9],
        font_size=8.2,
        center_cols={1},
        pad_v=30,
        space_after=2,
    )

    # =======================================================================
    # PAGE 7 — 5. DATABASE CHALLENGE SOLUTION (TOPIC 8)
    # =======================================================================
    add_heading_1(doc, "5.", "Database Challenge Solution (Topic 8)", page_break=True, space_before=0)
    add_para(
        doc,
        "Topic 8 requires a strict rule: a student can hold only one ACTIVE or VALIDATED internship at a "
        "time, yet must keep past COMPLETED and CANCELLED placements in the database. Putting a plain "
        "UNIQUE(student_id) constraint on internships would block returning students from taking a second "
        "internship the next year."
    )

    add_heading_2(doc, "5.1 Partial Unique Index", space_before=4)
    add_code_box(
        doc,
        "CREATE UNIQUE INDEX uq_one_active_internship_per_student\n"
        "    ON internships (student_id)\n"
        "    WHERE status IN ('ACTIVE', 'VALIDATED');",
    )
    add_para(
        doc,
        "Only ACTIVE and VALIDATED rows are indexed. In our seed data, Yacine Benali (student_id = 1) has "
        "COMPLETED internship_id = 1 and ACTIVE internship_id = 17 with no conflict. Adding a second ACTIVE "
        "or VALIDATED row for the same student immediately raises PostgreSQL UniqueViolation (SQLSTATE 23505)."
    )

    add_heading_2(doc, "5.2 PL/pgSQL Triggers (schema.sql)", space_before=4)
    add_table(
        doc,
        ["Trigger", "Event", "What it enforces"],
        [
            ["trg_applications_before_insert", "BEFORE INSERT (applications)", "PENDING applications require an OPEN offer and no active/validated internship for that student."],
            ["trg_applications_before_update", "BEFORE UPDATE (applications)", "Locks PK; only PENDING can change; ACCEPTED checks offer OPEN, free capacity, and no active placement."],
            ["trg_applications_after_update", "AFTER UPDATE (applications)", "When set to ACCEPTED, auto-creates an ACTIVE internship and closes the offer if full."],
            ["trg_offers_before_update", "BEFORE UPDATE (offers)", "Blocks changing company_id and prevents lowering capacity below accepted applications."],
            ["trg_internships_before_insert", "BEFORE INSERT (internships)", "Blocks creating an internship unless the matching application is ACCEPTED."],
            ["trg_internships_before_update", "BEFORE UPDATE (internships)", "Locks keys; allows only ACTIVE -> VALIDATED/CANCELLED and VALIDATED -> COMPLETED/CANCELLED."],
            ["trg_evaluations_before_insert_update", "BEFORE INS/UPD (evaluations)", "Blocks inserting or editing an evaluation on a CANCELLED internship."],
        ],
        [5.9, 3.9, 7.2],
        font_size=7.8,
        mono_cols={0},
        pad_v=32,
    )

    add_heading_2(doc, "5.3 Negative Tests (verify_constraints.sql)", space_before=4)
    add_para(
        doc,
        "We ran five negative tests on a throwaway PostgreSQL 19 database loaded from schema.sql, "
        "security_roles.sql, and seed.sql. Tests 1 to 4 each run inside their own BEGIN/ROLLBACK block "
        "so no test rows remain, while Test 5 (RBAC) is checked separately as internship_readonly. In "
        "Test 1, updating internship_id = 1 from COMPLETED to ACTIVE would hit the transition trigger "
        "before the index check, so we add an ACCEPTED application for (1, 13) and try a second ACTIVE "
        "internship to trigger uq_one_active_internship_per_student directly.",
        size=9.2,
    )
    add_table(
        doc,
        ["Test", "Seed IDs used", "Error returned by PostgreSQL 19"],
        [
            ["1 - Partial index", "student 1, offer 13 (ACTIVE)", "duplicate key value violates unique constraint \"uq_one_active_internship_per_student\""],
            ["2 - Trigger", "student 17, offer 13 (PENDING)", "An internship requires an ACCEPTED application for student 17 and offer 13"],
            ["3 - CHECK", "internship 17, score 25.00", "new row for relation \"evaluations\" violates check constraint \"chk_evaluations_score\""],
            ["4 - Trigger", "internship 16 (CANCELLED)", "Cannot evaluate a cancelled internship"],
            ["5 - RBAC", "internship_readonly DELETE offer 1", "permission denied for table offers"],
        ],
        [3.1, 4.9, 9.0],
        font_size=7.9,
        pad_v=32,
    )

    add_image(
        doc,
        SHOT_UNIQUE,
        max_w_cm=16.2,
        max_h_cm=5.0,
        caption="Figure 3: Running verify_constraints.sql in psql (Tests 1–4).",
    )

    # =======================================================================
    # PAGE 8 — 5.4 ANALYTICAL QUERIES SUMMARY
    # =======================================================================
    add_heading_1(doc, "5.4", "Analytical Queries (queries.sql)", page_break=True, space_before=0)
    add_para(
        doc,
        "queries.sql contains 8 SQL queries that use multi-table joins, GROUP BY/HAVING, FILTER clauses, "
        "CASE expressions, NOT EXISTS, and scalar subqueries. Queries 1 to 5 start with the comment tag "
        "-- [DASHBOARD] <Title>, so Koussai's Tkinter dashboard can parse and load them automatically."
    )

    add_table(
        doc,
        ["#", "Title", "Main SQL concepts", "Result on seed.sql"],
        [
            ["1 *", "Active & Validated Internships Overview", "4-table JOIN, IN filter, ORDER BY", "7 rows (2 ACTIVE, 5 VALIDATED)"],
            ["2 *", "Companies Ranked by Hosted Internships & Avg Score", "JOIN + LEFT JOIN, excludes CANCELLED, GROUP BY/HAVING, AVG/MIN/MAX", "12 companies (10 evaluated; Yassir: 17.33)"],
            ["3 *", "Open Offers With Remaining Available Slots", "LEFT JOIN, COUNT DISTINCT FILTER, HAVING capacity > occupied", "10 open offers with free slots"],
            ["4 *", "Senior Students Without an Active/Validated Internship", "year >= 3, NOT EXISTS subquery, pending/completed FILTER", "9 unplaced students (years 3–5)"],
            ["5 *", "Application Acceptance Rate by Company", "COUNT FILTER percentage, HAVING COUNT >= 2", "Acceptance rate (%) per company"],
            ["6", "Top-Rated Internships Above Overall Average Score", "v_internship_evaluations, scalar AVG subquery", "Overall avg: 15.37 / 20"],
            ["7", "Companies Attracting Above-Average Year Applicants", "GROUP BY/HAVING, AVG(s.year) > AVG(year)", "5 companies (avg year > 3.50)"],
            ["8", "Supervisor Workload & Evaluation Summary", "COUNT, SUM(CASE WHEN ...), AVG, STRING_AGG", "15 supervisors listed"],
        ],
        [1.1, 5.4, 6.4, 4.1],
        font_size=8.2,
        center_cols={0},
        pad_v=46,
    )
    add_para(doc, "* Tagged with -- [DASHBOARD] for automatic loading in the dashboard.", size=8.6, italic=True)

    add_heading_2(doc, "Matching the queries to schema.sql", space_before=4)
    add_para(
        doc,
        "The provided schema.sql has no gpa column on students, calls the offer limit capacity, stores "
        "supervisor_name on evaluations, and keeps one overall score out of 20. We adjusted queries 2, 3, 4, "
        "7 and 8 to use those columns. All 8 queries ran with psql -v ON_ERROR_STOP=1 on PostgreSQL 19 "
        "with no errors."
    )

    add_heading_2(doc, "Key results from the seeded database", space_before=5)
    add_code_box(
        doc,
        "Query 2  Top 3 companies by avg score:  Yassir (17.33), Algérie Poste (16.50), Mobilis (16.50)\n"
        "Query 3  Open offers with free slots:   10 out of 10 OPEN offers\n"
        "Query 6  Overall evaluation average:    15.37 / 20  (highest: 17.83 at Ooredoo Algérie)\n"
        "Query 7  Overall average student year:  3.50  (top: Algérie Télécom, 4 applicants, avg 4.75)\n"
        "View     internship_readonly check:     SELECT on v_internship_evaluations -> 18 rows",
    )

    add_image(
        doc,
        SHOT_QUERIES,
        max_w_cm=16.2,
        max_h_cm=6.5,
        caption="Figure 4: psql output for Query 2 and Query 5.",
    )

    # =======================================================================
    # PAGE 9 — 6. CYBERSECURITY & ACCESS CONTROL
    # =======================================================================
    add_heading_1(doc, "6.", "Cybersecurity and Access Control", page_break=True, space_before=0)
    add_para(
        doc,
        "Access control is enforced inside PostgreSQL, and user input is handled safely in Python, so faulty "
        "queries or malicious input cannot corrupt records or leak credentials."
    )

    add_heading_2(doc, "6.1 PostgreSQL Roles and Permissions (security_roles.sql)", space_before=4)
    add_para(
        doc,
        "The role script revokes all PUBLIC privileges on the database, schema, tables, and sequences. "
        "Our Tkinter client connects as internship_admin, never as the postgres superuser. Because students "
        "do not log in, security_roles.sql defines internship_readonly as the second role for audits and "
        "reporting and blocks it completely from admins."
    )

    add_table(
        doc,
        ["Object", "internship_admin", "internship_readonly", "PUBLIC"],
        [
            ["Database (enscs_internships)", "CONNECT", "CONNECT", "REVOKE ALL"],
            ["Schema (public)", "USAGE (no CREATE)", "USAGE (no CREATE)", "REVOKE ALL"],
            ["admins (hashes)", "SELECT, INSERT, UPDATE, DELETE", "DENIED", "REVOKE ALL"],
            ["students, companies, offers", "SELECT, INSERT, UPDATE, DELETE", "SELECT only", "REVOKE ALL"],
            ["applications, internships", "SELECT, INSERT, UPDATE, DELETE", "SELECT only", "REVOKE ALL"],
            ["evaluations", "SELECT, INSERT, UPDATE, DELETE", "SELECT only", "REVOKE ALL"],
            ["v_internship_evaluations", "SELECT", "SELECT", "REVOKE ALL"],
            ["Identity sequences", "USAGE, SELECT", "DENIED", "REVOKE ALL"],
            ["Superuser / CreateDB / CreateRole", "No / No / No", "No / No / No", "No"],
        ],
        [5.7, 4.6, 3.8, 2.9],
        font_size=8.2,
        center_cols={3},
        pad_v=38,
    )

    add_heading_2(doc, "6.2 Password Hashing and SQL Injection Prevention", space_before=5)
    add_item(doc, "All administrator passwords in seed.sql are hashed with bcrypt (cost 12, prefix $2b$12$). We verified in Python with bcrypt.checkpw() that the hash matches Admin@123 and that no plain-text password appears in the SQL transaction.", lead="bcrypt hashing: ")
    add_item(doc, "Every query sent through psycopg2 passes user values as %s parameter tuples instead of string concatenation or f-strings, which prevents SQL injection.", lead="Parameterized queries: ")
    add_item(doc, "When PostgreSQL raises UniqueViolation or RaiseException (for example from a trigger), the backend rolls back the transaction and shows an error popup instead of crashing or leaking credentials.", lead="Error handling: ")

    add_heading_2(doc, "Backend implementation excerpts", space_before=5)
    add_code_box(
        doc,
        "# database_adapter.py\n"
        "def fetch_one(sql, params=None):\n"
        "    with _cursor(dict_rows=True) as cur:\n"
        "        cur.execute(sql, params)\n"
        "        row = cur.fetchone()\n"
        "        return dict(row) if row else None\n"
        "\n"
        "# database_adapter.py (_cursor error handling)\n"
        "    except psycopg2.Error as err:\n"
        "        conn.rollback()\n"
        "        raise DatabaseError(_friendly(err)) from err\n"
        "\n"
        "# auth_service.py\n"
        "def authenticate(email, password):\n"
        "    row = db.fetch_one(\n"
        "        \"SELECT admin_id, email, password_hash, full_name FROM admins \"\n"
        "        \"WHERE lower(email) = lower(%s)\",\n"
        "        (email.strip(),),\n"
        "    )\n"
        "    if not row:\n"
        "        return None\n"
        "    try:\n"
        "        valid = bcrypt.checkpw(password.encode(\"utf-8\"), row[\"password_hash\"].encode(\"utf-8\"))\n"
        "    except ValueError:\n"
        "        valid = False\n"
        "    if not valid:\n"
        "        return None\n"
        "    return {\"admin_id\": row[\"admin_id\"], \"email\": row[\"email\"], \"full_name\": row[\"full_name\"]}\n",
    )

    add_image(
        doc,
        SHOT_RBAC,
        max_w_cm=16.2,
        max_h_cm=4.5,
        caption="Figure 5: RBAC checks as internship_readonly: offers and admins blocked, reporting view allowed.",
    )

    # =======================================================================
    # PAGE 10 — 7. GUI IMPLEMENTATION & SCREENSHOTS
    # =======================================================================
    add_heading_1(doc, "7.", "GUI Implementation and Screenshots", page_break=False, space_before=14)
    add_para(
        doc,
        "InternHub is the Tkinter client built by Koussai. It checks admin credentials with bcrypt, connects "
        "to PostgreSQL through psycopg2 as internship_admin, provides CRUD pages for every table, shows "
        "PostgreSQL errors in popup dialogs, and reads the -- [DASHBOARD] queries from queries.sql for its "
        "dashboard. All screenshots below were captured from the running app against the seeded database, "
        "signed in as admin1@enscs.edu.dz (Dr. Khaled Bencherif)."
    )

    add_heading_2(doc, "7.1 Login and Dashboard", space_before=6)
    add_image(
        doc,
        SHOT_GUI_LOGIN,
        max_w_cm=15.8,
        max_h_cm=9.5,
        caption="Figure 6: Login screen with the administrator credentials entered.",
    )
    add_image(
        doc,
        SHOT_GUI_DASHBOARD,
        max_w_cm=15.8,
        max_h_cm=8.5,
        caption="Figure 7: Dashboard after sign-in (20 students, 16 companies, 10 active offers, 5 pending applications, 7 ongoing internships).",
    )

    add_heading_2(doc, "7.2 Students and Companies", space_before=6)
    add_image(
        doc,
        SHOT_GUI_STUDENTS,
        max_w_cm=16.2,
        max_h_cm=10.4,
        caption="Figure 8: Students page with the 20 seeded students.",
    )
    add_image(
        doc,
        SHOT_GUI_COMPANIES,
        max_w_cm=16.2,
        max_h_cm=10.4,
        caption="Figure 9: Companies page with the 16 seeded companies.",
    )

    add_heading_2(doc, "7.3 Offers and Applications", space_before=6)
    add_image(
        doc,
        SHOT_GUI_OFFERS,
        max_w_cm=16.2,
        max_h_cm=10.4,
        caption="Figure 10: Offers page (20 offers with remaining places and OPEN/CLOSED status).",
    )
    add_image(
        doc,
        SHOT_GUI_APPLICATIONS,
        max_w_cm=16.2,
        max_h_cm=10.4,
        caption="Figure 11: Applications page (35 applications and their statuses).",
    )

    add_heading_2(doc, "7.4 Internships and Evaluations", space_before=6)
    add_image(
        doc,
        SHOT_GUI_INTERNSHIPS,
        max_w_cm=16.2,
        max_h_cm=10.4,
        caption="Figure 12: Internships page (18 internships with status badges).",
    )
    add_image(
        doc,
        SHOT_GUI_EVALUATIONS,
        max_w_cm=16.2,
        max_h_cm=10.4,
        caption="Figure 13: Evaluations page (15 evaluations with scores out of 20).",
    )

    add_heading_2(doc, "Conclusion", space_before=8)
    add_para(
        doc,
        "The database enforces the Topic 8 placement rule with a partial unique index and PL/pgSQL triggers, "
        "and InternHub exposes the full workflow through its Tkinter interface. All scripts ran without "
        "errors, the negative tests produced the expected failures, and every screenshot in this report "
        "comes from that running system."
    )

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT_DOCX)
    print(f"Saved: {OUTPUT_DOCX} ({OUTPUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_report()
