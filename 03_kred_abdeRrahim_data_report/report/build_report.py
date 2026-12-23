"""Generate the ENSCS Topic 8 Technical Report (Report.docx).

Reads the real repository diagrams when available and produces a clean,
publication-ready 8–10 page DOCX draft strictly matching:
  - 01_akeb_abdelKarim_db/sql/schema.sql
  - 01_akeb_abdelKarim_db/sql/security_roles.sql
  - 03_kred_abdeRrahim_data_report/sql/seed.sql
  - 03_kred_abdeRrahim_data_report/sql/queries.sql
  - 03_kred_abdeRrahim_data_report/sql/verify_constraints.sql
"""

from pathlib import Path
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
REPORT_DIR = Path(__file__).resolve().parent
REPO_ROOT = REPORT_DIR.parent.parent
ER_DIAGRAM = REPO_ROOT / "01_akeb_abdelKarim_db" / "diagrams" / "er_diagram.png"
REL_DIAGRAM = REPO_ROOT / "01_akeb_abdelKarim_db" / "diagrams" / "relational_schema.png"
OUTPUT_DOCX = REPORT_DIR / "Report.docx"

# ---------------------------------------------------------------------------
# Theme palette (ENSCS deep navy & cybersecurity slate)
# ---------------------------------------------------------------------------
NAVY = "0B2545"
BLUE = "1D4E89"
TEAL = "0F766E"
SLATE = "334155"
MUTED = "64748B"
BORDER = "CBD5E1"
ICE = "F0F4F8"
ZEBRA = "F8FAFC"
AMBER_BG = "FFFBEB"
AMBER_BORDER = "D97706"
AMBER_TEXT = "92400E"
CODE_BG = "0F172A"
CODE_TEXT = "E2E8F0"

RGB_NAVY = RGBColor(0x0B, 0x25, 0x45)
RGB_BLUE = RGBColor(0x1D, 0x4E, 0x89)
RGB_TEAL = RGBColor(0x0F, 0x76, 0x6E)
RGB_SLATE = RGBColor(0x33, 0x41, 0x55)
RGB_MUTED = RGBColor(0x64, 0x74, 0x8B)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_AMBER = RGBColor(0x92, 0x40, 0x0E)
RGB_CODE = RGBColor(0xE2, 0xE8, 0xF0)

FONT_BODY = "Calibri"
FONT_MONO = "Consolas"


# ---------------------------------------------------------------------------
# XML Helpers
# ---------------------------------------------------------------------------
def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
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


def set_cell_borders(cell, color=BORDER, sz="4", val="single", sides=("top", "bottom", "left", "right")) -> None:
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


def set_table_borders(table, color=BORDER, sz="4") -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{NAVY}"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(tblBorders)


def set_row_cant_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def set_col_widths(table, widths_cm: list[float]) -> None:
    table.autofit = False
    tblPr = table._tbl.tblPr
    tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    for old in tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(old)
    tblPr.append(tblLayout)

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
            cell = row.cells[idx]
            tcPr = cell._tc.get_or_add_tcPr()
            for old in tcPr.findall(qn("w:tcW")):
                tcPr.remove(old)
            tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(w * 566.929)}" w:type="dxa"/>'))


def add_bottom_border(paragraph, color=BLUE, sz="12") -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color}"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)


def add_page_number_field(paragraph, prefix="Page ", suffix="") -> None:
    r_pre = paragraph.add_run(prefix)
    r_pre.font.name = FONT_BODY
    r_pre.font.size = Pt(8.5)
    r_pre.font.color.rgb = RGB_MUTED

    fld = parse_xml(
        f'<w:fldSimple {nsdecls("w")} w:instr="PAGE">'
        f'  <w:r><w:rPr><w:rFonts w:ascii="{FONT_BODY}" w:hAnsi="{FONT_BODY}"/>'
        f'  <w:sz w:val="17"/><w:color w:val="{MUTED}"/></w:rPr><w:t>1</w:t></w:r>'
        f'</w:fldSimple>'
    )
    paragraph._p.append(fld)

    r_mid = paragraph.add_run(" / ")
    r_mid.font.name = FONT_BODY
    r_mid.font.size = Pt(8.5)
    r_mid.font.color.rgb = RGB_MUTED

    fld_tot = parse_xml(
        f'<w:fldSimple {nsdecls("w")} w:instr="NUMPAGES">'
        f'  <w:r><w:rPr><w:rFonts w:ascii="{FONT_BODY}" w:hAnsi="{FONT_BODY}"/>'
        f'  <w:sz w:val="17"/><w:color w:val="{MUTED}"/></w:rPr><w:t>9</w:t></w:r>'
        f'</w:fldSimple>'
    )
    paragraph._p.append(fld_tot)

    if suffix:
        r_suf = paragraph.add_run(suffix)
        r_suf.font.name = FONT_BODY
        r_suf.font.size = Pt(8.5)
        r_suf.font.color.rgb = RGB_MUTED


# ---------------------------------------------------------------------------
# High-level Layout Builders
# ---------------------------------------------------------------------------
def add_section_heading(doc: Document, number: str, title: str, space_before=10, page_break=False) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = page_break
    r_num = p.add_run(f"{number}  ")
    r_num.font.name = FONT_BODY
    r_num.font.size = Pt(14)
    r_num.font.bold = True
    r_num.font.color.rgb = RGB_TEAL
    r_t = p.add_run(title)
    r_t.font.name = FONT_BODY
    r_t.font.size = Pt(14)
    r_t.font.bold = True
    r_t.font.color.rgb = RGB_NAVY
    add_bottom_border(p, color=BLUE, sz="10")


def add_sub_heading(doc: Document, title: str, space_before=8) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    r.font.name = FONT_BODY
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = RGB_BLUE


def add_body(doc: Document, text: str, space_after=4, italic=False, size=9.5, color=RGB_SLATE) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    r.font.name = FONT_BODY
    r.font.size = Pt(size)
    r.font.italic = italic
    r.font.color.rgb = color
    return p


def add_bullet(doc: Document, lead: str, text: str, size=9.2) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.55)
    p.paragraph_format.first_line_indent = Cm(-0.3)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2.5)
    p.paragraph_format.line_spacing = 1.13
    rb = p.add_run("▪  ")
    rb.font.name = FONT_BODY
    rb.font.size = Pt(size - 1)
    rb.font.color.rgb = RGB_TEAL
    if lead:
        rl = p.add_run(lead)
        rl.font.name = FONT_BODY
        rl.font.size = Pt(size)
        rl.font.bold = True
        rl.font.color.rgb = RGB_NAVY
    rt = p.add_run(text)
    rt.font.name = FONT_BODY
    rt.font.size = Pt(size)
    rt.font.color.rgb = RGB_SLATE


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    widths_cm: list[float],
    font_size=8.4,
    header_fill=NAVY,
    mono_cols: set[int] | None = None,
    center_cols: set[int] | None = None,
    space_after=6,
    pad_v=58,
) -> None:
    mono_cols = mono_cols or set()
    center_cols = center_cols or set()
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color=BORDER, sz="4")

    # Header
    hdr_row = table.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        set_cell_shading(cell, header_fill)
        set_cell_margins(cell, top=pad_v + 12, bottom=pad_v + 12, left=95, right=95)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i in center_cols else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h)
        r.font.name = FONT_BODY
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = RGB_WHITE

    # Body rows
    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx + 1]
        set_row_cant_split(row)
        bg = ZEBRA if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=pad_v, bottom=pad_v, left=95, right=95)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = FONT_MONO if c_idx in mono_cols else FONT_BODY
            r.font.size = Pt(font_size - 0.3 if c_idx in mono_cols else font_size)
            r.font.color.rgb = RGB_NAVY if c_idx == 0 else RGB_SLATE

    set_col_widths(table, widths_cm)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(space_after)


def add_placeholder_box(doc: Document, label: str, caption: str = "", height_cm=2.2, width_cm=17.0) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, AMBER_BG)
    set_cell_borders(cell, color=AMBER_BORDER, sz="8", val="dashed")
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:trHeight {nsdecls("w")} w:val="{int(height_cm * 566.929)}" w:hRule="atLeast"/>'))
    set_row_cant_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2 if caption else 0)
    r = p.add_run(label)
    r.font.name = FONT_MONO
    r.font.size = Pt(8.8)
    r.font.bold = True
    r.font.color.rgb = RGB_AMBER

    if caption:
        p2 = cell.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(0)
        rc = p2.add_run(caption)
        rc.font.name = FONT_BODY
        rc.font.size = Pt(8.2)
        rc.font.italic = True
        rc.font.color.rgb = RGB_MUTED

    set_col_widths(tbl, [width_cm])
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(5)


def add_code_block(doc: Document, text: str, width_cm=17.0) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, CODE_BG)
    set_cell_borders(cell, color=NAVY, sz="6", val="single")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    set_row_cant_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(text.strip("\n"))
    r.font.name = FONT_MONO
    r.font.size = Pt(7.6)
    r.font.color.rgb = RGB_CODE

    set_col_widths(tbl, [width_cm])
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(5)


def add_fitted_image(doc: Document, img_path: Path, max_width_cm: float, max_height_cm: float, caption: str) -> None:
    if not img_path.exists():
        add_placeholder_box(doc, f"[INSERT IMAGE: {img_path.name}]", caption, height_cm=5.0)
        return

    with Image.open(img_path) as im:
        w_px, h_px = im.size
    ratio = w_px / h_px
    width_cm = max_width_cm
    height_cm = width_cm / ratio
    if height_cm > max_height_cm:
        height_cm = max_height_cm
        width_cm = height_cm * ratio

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(img_path), width=Cm(width_cm))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(0)
    cap.paragraph_format.space_after = Pt(6)
    rc = cap.add_run(caption)
    rc.font.name = FONT_BODY
    rc.font.size = Pt(8.3)
    rc.font.italic = True
    rc.font.color.rgb = RGB_MUTED


def add_caption_card_cell(cell, title: str, placeholder: str, height_cm=4.0) -> None:
    set_cell_shading(cell, AMBER_BG)
    set_cell_borders(cell, color=AMBER_BORDER, sz="8", val="dashed")
    set_cell_margins(cell, top=120, bottom=120, left=120, right=120)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    rt = p.add_run(title)
    rt.font.name = FONT_BODY
    rt.font.size = Pt(8.8)
    rt.font.bold = True
    rt.font.color.rgb = RGB_NAVY

    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(0)
    rp = p2.add_run(placeholder)
    rp.font.name = FONT_MONO
    rp.font.size = Pt(7.8)
    rp.font.color.rgb = RGB_AMBER


# ---------------------------------------------------------------------------
# Document Assembly
# ---------------------------------------------------------------------------
def build_report() -> None:
    doc = Document()

    # Global page setup: A4, clean 2.0 cm left/right, 1.8 cm top/bottom
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.4)
    section.bottom_margin = Cm(1.35)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(0.65)
    section.footer_distance = Cm(0.65)
    section.different_first_page_header_footer = True

    # Default Normal style
    normal = doc.styles["Normal"]
    normal.font.name = FONT_BODY
    normal.font.size = Pt(9.5)
    normal.font.color.rgb = RGB_SLATE

    # Running header (pages 2+)
    hdr = section.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.space_after = Pt(2)
    hr = hp.add_run("ENSCS — Topic 8: Internship Management System   |   Introduction to Databases (2026/2027)")
    hr.font.name = FONT_BODY
    hr.font.size = Pt(8.0)
    hr.font.color.rgb = RGB_MUTED
    add_bottom_border(hp, color=BORDER, sz="4")

    # Running footer (pages 2+)
    ftr = section.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(2)
    add_page_number_field(fp, prefix="Technical Report — Page ", suffix="  |  ENSCS")

    # =======================================================================
    # PAGE 1 — COVER PAGE
    # =======================================================================
    band = doc.add_table(rows=1, cols=1)
    band.alignment = WD_TABLE_ALIGNMENT.CENTER
    bcell = band.cell(0, 0)
    set_cell_shading(bcell, NAVY)
    set_cell_borders(bcell, color=NAVY, sz="4", val="none", sides=())
    set_cell_margins(bcell, top=180, bottom=180, left=220, right=220)
    bp = bcell.paragraphs[0]
    bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    br1 = bp.add_run("PEOPLE'S DEMOCRATIC REPUBLIC OF ALGERIA\n")
    br1.font.name = FONT_BODY
    br1.font.size = Pt(9.5)
    br1.font.bold = True
    br1.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    br2 = bp.add_run("MINISTRY OF HIGHER EDUCATION AND SCIENTIFIC RESEARCH\n")
    br2.font.name = FONT_BODY
    br2.font.size = Pt(10.5)
    br2.font.bold = True
    br2.font.color.rgb = RGB_WHITE
    br3 = bp.add_run("National Higher School of Cybersecurity (ENSCS)")
    br3.font.name = FONT_BODY
    br3.font.size = Pt(12.5)
    br3.font.bold = True
    br3.font.color.rgb = RGBColor(0x5E, 0xEA, 0xD4)
    set_col_widths(band, [17.0])

    # Spacer
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(65)
    sp.paragraph_format.space_after = Pt(6)
    sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_mod = sp.add_run("MODULE: INTRODUCTION TO DATABASES  •  ACADEMIC YEAR 2026 / 2027")
    r_mod.font.name = FONT_BODY
    r_mod.font.size = Pt(10.5)
    r_mod.font.bold = True
    r_mod.font.color.rgb = RGB_TEAL

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(10)
    p_title.paragraph_format.space_after = Pt(6)
    rt = p_title.add_run("TECHNICAL PROJECT REPORT")
    rt.font.name = FONT_BODY
    rt.font.size = Pt(13)
    rt.font.bold = True
    rt.font.color.rgb = RGB_MUTED

    # Title card
    tcard = doc.add_table(rows=1, cols=1)
    tcard.alignment = WD_TABLE_ALIGNMENT.CENTER
    tc = tcard.cell(0, 0)
    set_cell_shading(tc, ICE)
    set_cell_borders(tc, color=BLUE, sz="18", val="single", sides=("top", "bottom"))
    set_cell_margins(tc, top=280, bottom=280, left=260, right=260)
    tp = tc.paragraphs[0]
    tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp.paragraph_format.space_after = Pt(8)
    r_top = tp.add_run("TOPIC 8")
    r_top.font.name = FONT_BODY
    r_top.font.size = Pt(12)
    r_top.font.bold = True
    r_top.font.color.rgb = RGB_BLUE
    tp2 = tc.add_paragraph()
    tp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp2.paragraph_format.space_after = Pt(6)
    r_main = tp2.add_run("ENSCS Internship Management System")
    r_main.font.name = FONT_BODY
    r_main.font.size = Pt(23)
    r_main.font.bold = True
    r_main.font.color.rgb = RGB_NAVY
    tp3 = tc.add_paragraph()
    tp3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = tp3.add_run(
        "Normalized PostgreSQL 3NF Database, RBAC Security, Business-Rule Triggers,\n"
        "Analytical Reporting Queries & Python Tkinter Desktop Application"
    )
    r_sub.font.name = FONT_BODY
    r_sub.font.size = Pt(10.5)
    r_sub.font.color.rgb = RGB_SLATE
    set_col_widths(tcard, [17.0])

    sp2 = doc.add_paragraph()
    sp2.paragraph_format.space_before = Pt(48)
    sp2.paragraph_format.space_after = Pt(6)

    # Metadata block
    meta_rows = [
        ["Instructor", "Dr. Djahida Belayadi"],
        ["Group", "Group X  (replace with your official group number)"],
        ["Database Engine", "PostgreSQL 14+ (validated on PostgreSQL 14.25 & 19.0)"],
        ["Repository", "ENSCS-Internship-Management-System- (GitHub)"],
    ]
    add_styled_table(
        doc,
        ["Project Information", "Details"],
        meta_rows,
        [5.0, 12.0],
        font_size=9.5,
        header_fill=BLUE,
        space_after=14,
        pad_v=85,
    )

    # Team table
    p_team = doc.add_paragraph()
    p_team.paragraph_format.space_before = Pt(12)
    p_team.paragraph_format.space_after = Pt(4)
    rtm = p_team.add_run("Submitted by — Project Team Members")
    rtm.font.name = FONT_BODY
    rtm.font.size = Pt(10.5)
    rtm.font.bold = True
    rtm.font.color.rgb = RGB_NAVY

    team_rows = [
        ["Person A", "akeb_abdelKarim  —  [Full Name]", "Database Architect (Day 1): ERD, 3NF schema, triggers, RBAC"],
        ["Person B", "bel_Koussai  —  [Full Name]", "GUI & Backend Developer (Day 2): Tkinter app, psycopg2, bcrypt"],
        ["Person C", "kred_abdeRrahim  —  [Full Name]", "Data & Report Lead (Day 3): seed.sql, queries.sql, Report.docx"],
    ]
    add_styled_table(
        doc,
        ["Role", "Team Member / GitHub Handle", "Owned Folder & Core Deliverables"],
        team_rows,
        [2.4, 6.4, 8.2],
        font_size=8.8,
        header_fill=NAVY,
        space_after=24,
        pad_v=80,
    )

    # Bottom footer line on cover
    p_cov_f = doc.add_paragraph()
    p_cov_f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_f.paragraph_format.space_before = Pt(40)
    rcf = p_cov_f.add_run("Sidi Abdellah, Algiers, Algeria  •  December 2026")
    rcf.font.name = FONT_BODY
    rcf.font.size = Pt(9.5)
    rcf.font.color.rgb = RGB_MUTED

    # =======================================================================
    # PAGE 2 — SECTION 1: PROBLEM ANALYSIS & SECTION 2: CONCEPTUAL DESIGN
    # =======================================================================
    add_section_heading(doc, "1.", "Problem Analysis & Objectives", space_before=0, page_break=True)
    add_body(
        doc,
        "The ENSCS Internship Management System centralizes the full lifecycle of engineering internships "
        "managed by the school's internship office: tracking partner companies, publishing capacity-limited "
        "internship offers, processing student applications, recording placements, and storing supervisor "
        "evaluations. Manual spreadsheets cannot reliably enforce cross-table rules such as preventing a "
        "student from holding two simultaneous active internships or blocking evaluations for cancelled placements."
    )

    add_sub_heading(doc, "1.1 Core Project Objectives", space_before=5)
    add_bullet(doc, "Data Integrity in 3NF: ", "Eliminate redundancy and update anomalies across 7 normalized tables with explicit PK, FK, UNIQUE, NOT NULL, and CHECK constraints.")
    add_bullet(doc, "Database-Level Business Rules: ", "Enforce the Topic 8 uniqueness challenge (at most one ACTIVE or VALIDATED internship per student) directly inside PostgreSQL via a partial unique index and 7 validation/lifecycle triggers.")
    add_bullet(doc, "Decision-Support Analytics: ", "Provide 8 SQL queries (5 auto-loaded into the GUI Dashboard) covering active placements, company rankings, open slot capacity, student eligibility, acceptance rates, and supervisor workload.")
    add_bullet(doc, "Defense-in-Depth Security: ", "Apply least-privilege RBAC roles (internship_admin vs. internship_readonly), bcrypt password hashing (cost 12), and parameterized %s queries to mitigate SQL injection.")
    add_bullet(doc, "Semester 2 Java OOP Continuity: ", "Because all business rules, constraints, and RBAC live cleanly inside PostgreSQL, the exact same database schema and seed data can be reused unchanged by a Semester 2 Java OOP (JDBC/JavaFX) client without redesigning the data layer.")

    add_sub_heading(doc, "1.2 Technology Stack Justification", space_before=5)
    stack_rows = [
        ["PostgreSQL 14+", "Relational DBMS", "Native support for partial unique indexes, PL/pgSQL triggers, IDENTITY keys, FILTER aggregates, and strict role-based GRANT/REVOKE security."],
        ["Python 3.10+ & Tkinter", "Desktop GUI", "Cross-platform standard-library GUI requiring zero heavy browser dependencies; fast prototyping for Login, CRUD tabs, and Dashboard views."],
        ["psycopg2", "Database Driver", "Mature PostgreSQL adapter supporting server-side parameter binding (%s), clean transaction rollbacks, and typed exception handling (UniqueViolation, RaiseException)."],
        ["bcrypt (cost 12)", "Password Hashing", "Industry-standard adaptive hashing with per-password random salts; protects administrator credentials in the admins table against rainbow-table and brute-force attacks."],
    ]
    add_styled_table(
        doc,
        ["Technology", "Layer", "Justification"],
        stack_rows,
        [3.6, 2.8, 10.6],
        font_size=8.0,
        space_after=4,
        pad_v=36,
    )

    add_section_heading(doc, "2.", "Conceptual Design (E-R Diagram)", space_before=6)
    add_body(
        doc,
        "The conceptual model captures 7 entities managed by the internship office. Note that only office "
        "administrators log in to the desktop application (admins), while students are managed records "
        "without login credentials. Weak entities include applications (identified jointly by student_id and "
        "offer_id) and evaluations (identified 1-to-1 by internship_id).",
        space_after=3,
        size=8.9,
    )

    card_rows = [
        ["companies — offers", "1 : N", "A company publishes zero or more offers; every offer belongs to exactly one company (ON DELETE RESTRICT)."],
        ["students — offers (via applications)", "M : N", "A student may apply to many offers and an offer receives many applications; composite PK prevents duplicate applications."],
        ["applications — internships", "1 : 0..1", "An internship placement references its matching (student_id, offer_id) application via a composite FK; trigger requires ACCEPTED status."],
        ["internships — evaluations", "1 : 0..1", "Each non-cancelled internship receives at most one supervisor evaluation; deleting an internship cascades to its evaluation."],
        ["admins (standalone)", "—", "Stores office login accounts (email + bcrypt password_hash) separated from domain tables for least-privilege access."],
    ]
    add_styled_table(
        doc,
        ["Relationship", "Cardinality", "Business Meaning"],
        card_rows,
        [4.8, 1.9, 10.3],
        font_size=7.9,
        center_cols={1},
        space_after=3,
        pad_v=32,
    )

    p_er_break = doc.add_paragraph()
    p_er_break.paragraph_format.page_break_before = True
    p_er_break.paragraph_format.space_before = Pt(0)
    p_er_break.paragraph_format.space_after = Pt(4)
    p_er_break.paragraph_format.keep_with_next = True
    r_er_h = p_er_break.add_run("2.1  Entity-Relationship Diagram (Full-Page View)")
    r_er_h.font.name = FONT_BODY
    r_er_h.font.size = Pt(11.5)
    r_er_h.font.bold = True
    r_er_h.font.color.rgb = RGB_BLUE

    add_fitted_image(
        doc,
        ER_DIAGRAM,
        max_width_cm=16.8,
        max_height_cm=22.5,
        caption="Figure 1: Entity-Relationship Diagram (source: 01_akeb_abdelKarim_db/diagrams/er_diagram.png).",
    )

    # =======================================================================
    # PAGE 3 — SECTION 3: LOGICAL DESIGN & 3NF NORMALIZATION PROOF
    # =======================================================================
    add_section_heading(doc, "3.", "Logical Design & 3NF Normalization Proof", space_before=0, page_break=True)
    add_body(
        doc,
        "Mapping the E-R model into PostgreSQL yields 7 strictly normalized tables (Third Normal Form) "
        "plus 1 read-only reporting view (v_internship_evaluations). Primary keys are underlined in bold "
        "notation below; foreign keys are marked with (FK)."
    )

    add_sub_heading(doc, "3.1 Relational Schema Notation", space_before=4)
    rel_text = (
        "admins       (admin_id PK, email UNIQUE, password_hash, full_name)\n"
        "students     (student_id PK, email UNIQUE, full_name, program, year)\n"
        "companies    (company_id PK, name UNIQUE, sector, phone, email, address)\n"
        "offers       (offer_id PK, company_id FK→companies, title, description, location, start_date, end_date, capacity, status)\n"
        "applications (student_id PK/FK→students, offer_id PK/FK→offers, motivation, status, applied_date)\n"
        "internships  (internship_id PK, (student_id, offer_id) FK→applications, status, start_date, end_date)\n"
        "evaluations  (internship_id PK/FK→internships, supervisor_name, score, comments, eval_date)\n\n"
        "VIEW v_internship_evaluations AS\n"
        "  JOIN internships + students + offers + companies + LEFT JOIN evaluations\n"
        "  (projects student_name, company_name, offer_title, internship_status, supervisor_name, score, comments, eval_date)"
    )
    add_code_block(doc, rel_text)

    add_fitted_image(
        doc,
        REL_DIAGRAM,
        max_width_cm=15.4,
        max_height_cm=5.6,
        caption="Figure 2: Relational Schema Diagram (source: 01_akeb_abdelKarim_db/diagrams/relational_schema.png).",
    )

    add_sub_heading(doc, "3.2 Formal Normalization Proof (1NF → 2NF → 3NF)", space_before=3)
    norm_rows = [
        [
            "1NF\n(Atomicity)",
            "Every attribute stores a single atomic value with no repeating groups or comma-separated lists. "
            "Multiple applications per student or multiple offers per company are decomposed into separate rows "
            "in applications and offers, each with a well-defined primary key.",
        ],
        [
            "2NF\n(No Partial FD)",
            "Six tables use single-column primary keys (admins, students, companies, offers, internships, evaluations), "
            "so partial functional dependencies are impossible. The only composite PK is applications(student_id, offer_id): "
            "motivation, status, and applied_date all depend on the ENTIRE pair (student_id, offer_id) — not on the student "
            "alone or the offer alone. Student attributes (full_name, program, year) live strictly in students; offer attributes "
            "(title, capacity, dates) live strictly in offers.",
        ],
        [
            "3NF\n(No Transitive FD)",
            "Every non-key attribute depends directly on the key, the whole key, and nothing but the key. "
            "Company contact details (sector, phone, email, address) are kept in companies rather than duplicated in offers "
            "(preventing offer → company_id → phone). Derived attributes such as remaining_places (capacity − accepted count) "
            "are NOT stored on offers; they are computed dynamically in SQL queries to prevent inconsistency. Similarly, "
            "v_internship_evaluations computes combined placement-and-grade reporting dynamically via JOINs.",
        ],
    ]
    add_styled_table(
        doc,
        ["Normal Form", "Verification Across All 7 Tables"],
        norm_rows,
        [3.1, 13.9],
        font_size=8.2,
        space_after=4,
        pad_v=42,
    )

    add_sub_heading(doc, "3.3 Key Referential Integrity Highlights", space_before=4)
    add_bullet(doc, "Composite Foreign Key on internships: ", "internships(student_id, offer_id) REFERENCES applications(student_id, offer_id) guarantees at the structural level that an internship can never exist for a student/offer pair without a corresponding application record (ON DELETE RESTRICT ON UPDATE CASCADE).")
    add_bullet(doc, "Weak Entity Evaluations: ", "Using internship_id directly as the PRIMARY KEY of evaluations enforces a strict maximum of one evaluation per internship without introducing a redundant surrogate key.")
    add_bullet(doc, "No Redundant Columns: ", "supervisor_name belongs exclusively to evaluations (not duplicated on internships), and remaining_places is derived dynamically rather than persisted.")

    # =======================================================================
    # PAGES 4–5 — SECTION 4: DATA DICTIONARY (ALL 7 REAL TABLES)
    # =======================================================================
    add_section_heading(doc, "4.", "Data Dictionary (Complete 3NF Schema)", space_before=0, page_break=True)
    add_body(
        doc,
        "The following tables document the exact column names, PostgreSQL data types, and integrity "
        "constraints implemented in 01_akeb_abdelKarim_db/sql/schema.sql (commit 1ec8aa3)."
    )

    dd_tables = [
        ("Table 1 — admins (Office Login Accounts)", [
            ["admin_id", "INTEGER", "PK, GENERATED BY DEFAULT AS IDENTITY"],
            ["email", "VARCHAR(150)", "NOT NULL, UNIQUE, CHECK (chk_admins_email regex)"],
            ["password_hash", "VARCHAR(255)", "NOT NULL (bcrypt hash, cost 12)"],
            ["full_name", "VARCHAR(120)", "NOT NULL"],
        ]),
        ("Table 2 — students (Managed Student Records)", [
            ["student_id", "INTEGER", "PK, GENERATED BY DEFAULT AS IDENTITY"],
            ["email", "VARCHAR(150)", "NOT NULL, UNIQUE, CHECK (chk_students_email regex)"],
            ["full_name", "VARCHAR(120)", "NOT NULL"],
            ["program", "VARCHAR(100)", "NOT NULL"],
            ["year", "SMALLINT", "NOT NULL, CHECK (year BETWEEN 1 AND 5)  [1=1CP .. 5=3CS]"],
        ]),
        ("Table 3 — companies (Partner Organizations)", [
            ["company_id", "INTEGER", "PK, GENERATED BY DEFAULT AS IDENTITY"],
            ["name", "VARCHAR(150)", "NOT NULL, UNIQUE"],
            ["sector", "VARCHAR(100)", "Nullable"],
            ["phone", "VARCHAR(30)", "Nullable"],
            ["email", "VARCHAR(150)", "Nullable, CHECK (email IS NULL OR regex)"],
            ["address", "VARCHAR(255)", "Nullable"],
        ]),
        ("Table 4 — offers (Internship Offers)", [
            ["offer_id", "INTEGER", "PK, GENERATED BY DEFAULT AS IDENTITY"],
            ["company_id", "INTEGER", "NOT NULL, FK → companies(company_id) ON DELETE RESTRICT ON UPDATE CASCADE"],
            ["title", "VARCHAR(150)", "NOT NULL"],
            ["description", "TEXT", "Nullable"],
            ["location", "VARCHAR(150)", "Nullable"],
            ["start_date", "DATE", "NOT NULL"],
            ["end_date", "DATE", "NOT NULL, CHECK (end_date > start_date)"],
            ["capacity", "INTEGER", "NOT NULL, CHECK (capacity > 0)"],
            ["status", "VARCHAR(10)", "NOT NULL, DEFAULT 'OPEN', CHECK (status IN ('OPEN', 'CLOSED'))"],
        ]),
    ]
    for heading, rows in dd_tables:
        add_sub_heading(doc, heading, space_before=6)
        add_styled_table(
            doc,
            ["Column Name", "Data Type", "Constraints & Notes"],
            rows,
            [3.6, 3.0, 10.4],
            font_size=8.2,
            mono_cols={0, 1},
            space_after=5,
            pad_v=48,
        )

    add_section_heading(doc, "4.", "Data Dictionary (Continued)", space_before=0, page_break=True)
    dd_tables_2 = [
        ("Table 5 — applications (Weak Entity — Composite Primary Key)", [
            ["student_id", "INTEGER", "PK (1/2), NOT NULL, FK → students(student_id) ON DELETE CASCADE ON UPDATE CASCADE"],
            ["offer_id", "INTEGER", "PK (2/2), NOT NULL, FK → offers(offer_id) ON DELETE CASCADE ON UPDATE CASCADE"],
            ["motivation", "TEXT", "Nullable"],
            ["status", "VARCHAR(12)", "NOT NULL, DEFAULT 'PENDING', CHECK (status IN ('PENDING','ACCEPTED','REJECTED','WITHDRAWN'))"],
            ["applied_date", "DATE", "NOT NULL, DEFAULT CURRENT_DATE"],
        ]),
        ("Table 6 — internships (Placements — Composite FK + Partial Unique Index)", [
            ["internship_id", "INTEGER", "PK, GENERATED BY DEFAULT AS IDENTITY"],
            ["student_id", "INTEGER", "NOT NULL, composite FK (1/2) → applications(student_id, offer_id)"],
            ["offer_id", "INTEGER", "NOT NULL, composite FK (2/2) → applications(student_id, offer_id)"],
            ["status", "VARCHAR(10)", "NOT NULL, DEFAULT 'ACTIVE', CHECK (status IN ('ACTIVE','VALIDATED','COMPLETED','CANCELLED'))"],
            ["start_date", "DATE", "NOT NULL"],
            ["end_date", "DATE", "NOT NULL, CHECK (end_date > start_date)"],
            ["[partial index]", "UNIQUE INDEX", "uq_one_active_internship_per_student ON (student_id) WHERE status IN ('ACTIVE','VALIDATED')"],
        ]),
        ("Table 7 — evaluations (Weak Entity — One Evaluation per Internship)", [
            ["internship_id", "INTEGER", "PK, NOT NULL, FK → internships(internship_id) ON DELETE CASCADE ON UPDATE CASCADE"],
            ["supervisor_name", "VARCHAR(120)", "NOT NULL"],
            ["score", "NUMERIC(4,2)", "NOT NULL, CHECK (score >= 0 AND score <= 20)"],
            ["comments", "TEXT", "Nullable"],
            ["eval_date", "DATE", "NOT NULL, DEFAULT CURRENT_DATE"],
        ]),
    ]
    for heading, rows in dd_tables_2:
        add_sub_heading(doc, heading, space_before=4)
        add_styled_table(
            doc,
            ["Column Name", "Data Type", "Constraints & Notes"],
            rows,
            [3.6, 3.0, 10.4],
            font_size=8.0,
            mono_cols={0, 1},
            space_after=3,
            pad_v=34,
        )

    add_sub_heading(doc, "Reporting View — v_internship_evaluations", space_before=4)
    add_body(
        doc,
        "A unified read-only SQL view joining internships (i), students (s), offers (o), companies (c), "
        "and a LEFT JOIN to evaluations (e). It exposes 15 columns for reporting, the GUI Dashboard, and "
        "the internship_readonly audit role without exposing any credentials from admins.",
        space_after=3,
        size=8.9,
    )
    add_styled_table(
        doc,
        ["Seeded Dataset Summary (03_kred_abdeRrahim_data_report/sql/seed.sql)", "Rows", "Key Distribution / Notes"],
        [
            ["admins", "5", "admin1..admin5@enscs.edu.dz (bcrypt cost-12 hash for Admin@123)"],
            ["students", "20", "student1..student20@enscs.edu.dz; year 1..5 (1CP..3CS)"],
            ["companies", "16", "Algerian & cybersecurity firms across 6 cities (Alger, Oran, Sétif, Béjaïa, BBA, Constantine)"],
            ["offers", "20", "10 CLOSED (past 2026) + 10 OPEN (upcoming with remaining capacity)"],
            ["applications", "35", "18 ACCEPTED, 5 PENDING (valid open offers), 7 REJECTED, 5 WITHDRAWN"],
            ["internships", "18", "10 COMPLETED, 5 VALIDATED, 2 ACTIVE, 1 CANCELLED (all backed by ACCEPTED apps)"],
            ["evaluations", "15", "Only COMPLETED/VALIDATED internships; scores 12.33–17.83 (avg 15.37)"],
        ],
        [7.6, 1.5, 7.9],
        font_size=8.0,
        center_cols={1},
        space_after=2,
        pad_v=32,
    )

    # =======================================================================
    # PAGE 6 — SECTION 5: DATABASE CHALLENGE SOLUTION (TOPIC 8)
    # =======================================================================
    add_section_heading(doc, "5.", "Database Challenge Solution (Topic 8)", space_before=0, page_break=True)
    add_body(
        doc,
        "Topic 8's signature database challenge is preventing a student from holding more than one active "
        "or validated internship simultaneously while still allowing full historical records (COMPLETED and "
        "CANCELLED placements). A standard UNIQUE(student_id) constraint would fail because it blocks "
        "returning students from completing multiple internships across academic years."
    )

    add_sub_heading(doc, "5.1 Partial Unique Index (Primary Enforcement)", space_before=5)
    add_code_block(
        doc,
        "CREATE UNIQUE INDEX uq_one_active_internship_per_student\n"
        "    ON internships (student_id)\n"
        "    WHERE status IN ('ACTIVE', 'VALIDATED');",
    )
    add_body(
        doc,
        "Only rows whose status is ACTIVE or VALIDATED enter the index B-tree. As a result, Yacine Benali "
        "(student_id = 1) legitimately holds COMPLETED internship_id = 1 (offer 1) alongside ACTIVE "
        "internship_id = 17 (offer 11), while any attempt to insert or transition a second ACTIVE/VALIDATED "
        "row for student_id = 1 immediately raises SQLSTATE 23505 (UniqueViolation)."
    )

    add_sub_heading(doc, "5.2 PL/pgSQL Business-Rule Triggers (7 Active Triggers)", space_before=5)
    trig_rows = [
        ["trg_applications_before_insert", "BEFORE INSERT on applications", "For PENDING rows, requires an OPEN offer and checks the student has no ACTIVE/VALIDATED internship."],
        ["trg_applications_before_update", "BEFORE UPDATE on applications", "Blocks PK edits; only PENDING may change; ACCEPTED requires OPEN offer, free capacity, and no active internship."],
        ["trg_applications_after_update", "AFTER UPDATE on applications", "Accepting an application auto-creates an ACTIVE internship using offer dates; auto-closes the offer when full."],
        ["trg_offers_before_update", "BEFORE UPDATE on offers", "Prevents changing company_id; blocks reducing capacity below the number of ACCEPTED applications."],
        ["trg_internships_before_insert", "BEFORE INSERT on internships", "Requires an existing ACCEPTED application for the exact (student_id, offer_id) pair."],
        ["trg_internships_before_update", "BEFORE UPDATE on internships", "Blocks key edits; enforces valid state machine: ACTIVE → VALIDATED|CANCELLED; VALIDATED → COMPLETED|CANCELLED."],
        ["trg_evaluations_before_insert_update", "BEFORE INSERT/UPDATE on evaluations", "Raises an exception when attempting to evaluate a CANCELLED internship."],
    ]
    add_styled_table(
        doc,
        ["Trigger Name", "Event & Table", "Enforced Business Rule"],
        trig_rows,
        [5.8, 3.8, 7.4],
        font_size=7.6,
        mono_cols={0},
        space_after=4,
        pad_v=34,
    )

    add_sub_heading(doc, "5.3 Negative Constraint Verification (verify_constraints.sql)", space_before=3)
    neg_rows = [
        ["Test 1 — Partial Index", "student_id = 1, offer_id = 13 (ACTIVE)", "duplicate key value violates unique constraint \"uq_one_active_internship_per_student\""],
        ["Test 2 — Trigger", "student_id = 17, offer_id = 13 (PENDING)", "An internship requires an ACCEPTED application for student 17 and offer 13"],
        ["Test 3 — CHECK", "internship_id = 17, score = 25.00", "new row for relation \"evaluations\" violates check constraint \"chk_evaluations_score\""],
        ["Test 4 — Trigger", "internship_id = 16 (CANCELLED)", "Cannot evaluate a cancelled internship"],
        ["Test 5 — RBAC", "internship_readonly DELETE offer_id = 1", "permission denied for table offers"],
    ]
    add_styled_table(
        doc,
        ["Test Case", "Seeded Target", "Verified PostgreSQL 19 Error Output"],
        neg_rows,
        [3.6, 4.8, 8.6],
        font_size=7.7,
        space_after=4,
        pad_v=32,
    )

    add_placeholder_box(
        doc,
        "[INSERT IMAGE: psql partial unique index error screenshot]",
        "Capture from verify_constraints.sql Test 1 showing: ERROR: duplicate key value violates unique constraint \"uq_one_active_internship_per_student\"",
        height_cm=2.7,
    )

    # =======================================================================
    # PAGE 7 — SECTION 5.4: ANALYTICAL QUERIES SUMMARY (8 QUERIES)
    # =======================================================================
    add_section_heading(doc, "5.4", "Analytical SQL Queries Summary (queries.sql)", space_before=0, page_break=True)
    add_body(
        doc,
        "Eight non-trivial PostgreSQL analytical queries were authored in "
        "03_kred_abdeRrahim_data_report/sql/queries.sql and validated with ON_ERROR_STOP=1 on PostgreSQL 19 "
        "against the real schema and seeded data. The first five carry the -- [DASHBOARD] <Title> marker "
        "so Person B's Tkinter Query Dashboard can discover, label, and execute them automatically without code edits."
    )

    q_rows = [
        ["1 [DASHBOARD]", "Active & Validated Internships Overview", "4-table JOIN (internships, students, offers, companies), IN filter, ordered by status/start date.", "7 rows (2 ACTIVE, 5 VALIDATED)"],
        ["2 [DASHBOARD]", "Companies Ranked by Hosted Internships & Avg Score", "JOIN + LEFT JOIN evaluations, excludes CANCELLED, GROUP BY / HAVING, ROUND/AVG/MIN/MAX.", "10 companies (top avg: Yassir 17.33)"],
        ["3 [DASHBOARD]", "Open Offers With Remaining Available Slots", "LEFT JOIN + COUNT DISTINCT FILTER (ACTIVE/VALIDATED), HAVING capacity > occupied.", "10 OPEN offers with free slots"],
        ["4 [DASHBOARD]", "Senior Students Without an Active/Validated Internship", "Engineering cycle (year >= 3) + NOT EXISTS subquery + pending/completed FILTER counts.", "All eligible unplaced senior students"],
        ["5 [DASHBOARD]", "Application Acceptance Rate by Company", "Multi-table JOIN + conditional COUNT FILTER percentages, HAVING COUNT(*) >= 2.", "Company conversion rates (%)"],
        ["6 (Report)", "Top-Rated Internships Above Overall Average Score", "Queries v_internship_evaluations with scalar AVG subquery and delta_vs_avg calculation.", "Overall avg: 15.37 / 20"],
        ["7 (Report)", "Companies Attracting Above-Average Year Applicants", "GROUP BY + HAVING COUNT >= 2 and AVG(s.year) > (SELECT AVG(year) FROM students).", "5 companies (avg year > 3.50)"],
        ["8 (Report)", "Supervisor Workload & Evaluation Summary", "COUNT(*) + SUM(CASE WHEN status ...) + AVG(score) + STRING_AGG company list.", "15 supervisors summarized"],
    ]
    add_styled_table(
        doc,
        ["#", "Query Title", "SQL Techniques Used", "Verified Result Summary"],
        q_rows,
        [2.3, 4.9, 6.2, 3.6],
        font_size=8.0,
        space_after=8,
        pad_v=58,
    )

    add_sub_heading(doc, "Adaptation Note — Consistency With Frozen Schema", space_before=4)
    add_body(
        doc,
        "In the frozen schema pushed by Person A (01_akeb_abdelKarim_db/sql/schema.sql), students does not "
        "store a gpa attribute, offers uses capacity instead of max_slots, supervisor_name lives on evaluations, "
        "and evaluations records a single score (0–20). Queries 2, 3, 4, 7, and 8 were adapted cleanly to those "
        "exact column names while preserving every analytical pattern (joins, GROUP BY/HAVING, FILTER, CASE, "
        "NOT EXISTS, and scalar subqueries)."
    )

    add_sub_heading(doc, "Live Snapshot — Selected Query Outputs (PostgreSQL 19)", space_before=6)
    snap_text = (
        "Query 6 (Overall average):    15.37 / 20   (15 evaluated internships; top score: 17.83 — Ooredoo Algérie)\n"
        "Query 7 (Overall avg year):   3.50         (top applicant avg: Algérie Télécom — 4 applicants, avg year 4.75)\n"
        "Query 2 (Top 3 companies):    Yassir (17.33), Algérie Poste (16.50), Mobilis (16.50)\n"
        "Query 3 (Open offers):        10 / 10 OPEN offers have remaining capacity >= 1\n"
        "RBAC View Check:              internship_readonly SELECT on v_internship_evaluations → 18 rows, avg 15.37"
    )
    add_code_block(doc, snap_text)

    add_placeholder_box(
        doc,
        "[INSERT IMAGE: pgAdmin / psql output screenshot of Query 2 or Query 5]",
        "Optional supporting screenshot showing live execution of analytical queries against enscs_internships.",
        height_cm=3.2,
    )

    # =======================================================================
    # PAGE 8 — SECTION 6: CYBERSECURITY & ACCESS CONTROL
    # =======================================================================
    add_section_heading(doc, "6.", "Cybersecurity & Access Control", space_before=0, page_break=True)
    add_body(
        doc,
        "As a National Higher School of Cybersecurity project, security is enforced at three independent "
        "layers: least-privilege database roles (RBAC), adaptive password hashing (bcrypt), and strict "
        "SQL-injection prevention via parameterized queries."
    )

    add_sub_heading(doc, "6.1 RBAC Permission Matrix (01_akeb_abdelKarim_db/sql/security_roles.sql)", space_before=4)
    add_body(
        doc,
        "All default PUBLIC privileges on the database, schema, tables, and sequences are explicitly revoked. "
        "The desktop application never connects as the postgres superuser; it uses dedicated least-privilege "
        "roles. (Note: the real role script defines internship_admin and internship_readonly rather than a "
        "student login role, matching the design where only the internship office logs in.)"
    )

    rbac_rows = [
        ["Database (enscs_internships)", "CONNECT", "CONNECT", "REVOKE ALL"],
        ["Schema (public)", "USAGE (no CREATE)", "USAGE (no CREATE)", "REVOKE ALL"],
        ["admins (login credentials)", "SELECT, INSERT, UPDATE, DELETE", "DENIED (no access)", "REVOKE ALL"],
        ["students, companies, offers", "SELECT, INSERT, UPDATE, DELETE", "SELECT only", "REVOKE ALL"],
        ["applications, internships", "SELECT, INSERT, UPDATE, DELETE", "SELECT only", "REVOKE ALL"],
        ["evaluations", "SELECT, INSERT, UPDATE, DELETE", "SELECT only", "REVOKE ALL"],
        ["v_internship_evaluations (view)", "SELECT", "SELECT", "REVOKE ALL"],
        ["Identity sequences", "USAGE, SELECT", "DENIED", "REVOKE ALL"],
        ["NOSUPERUSER / NOCREATEDB / NOCREATEROLE", "Yes", "Yes", "—"],
    ]
    add_styled_table(
        doc,
        ["Database Object", "internship_admin", "internship_readonly", "PUBLIC"],
        rbac_rows,
        [5.6, 4.6, 3.8, 3.0],
        font_size=8.0,
        center_cols={3},
        space_after=6,
        pad_v=46,
    )

    add_sub_heading(doc, "6.2 Password Hashing (bcrypt) & SQL Injection Prevention", space_before=5)
    add_bullet(doc, "bcrypt Password Hashing (cost 12): ", "Administrator passwords are never stored in plaintext. seed.sql inserts verified $2b$12$ bcrypt hashes (salted, 2^12 key-stretching rounds) into admins.password_hash. Verification uses bcrypt.checkpw(input_bytes, stored_hash_bytes) in constant time.")
    add_bullet(doc, "Parameterized Queries (%s): ", "Every psycopg2 query passes user input exclusively as bound parameter tuples — never via Python f-strings or concatenation — neutralizing tautology, UNION, and stacked-query SQL injection payloads.")
    add_bullet(doc, "Safe Exception Handling: ", "Database constraint and trigger violations (UniqueViolation, CheckViolation, RaiseException) are caught cleanly, transactions are rolled back, and user-friendly popup messages are displayed without leaking stack traces or DB credentials.")

    add_placeholder_box(
        doc,
        "[INSERT CODE SNIPPET: app/db.py & app/auth.py]",
        "Paste Person B's psycopg2 parameterized connection/query helper and bcrypt.checkpw() login verification snippet once finalized on Day 2.",
        height_cm=3.7,
    )

    add_placeholder_box(
        doc,
        "[INSERT IMAGE: psql RBAC permission denied screenshot]",
        "Run: psql -h localhost -p 5432 -U internship_readonly -d enscs_internships -c \"DELETE FROM offers WHERE offer_id = 1;\"\n"
        "Expected: ERROR: permission denied for table offers",
        height_cm=2.9,
    )

    # =======================================================================
    # PAGE 9 — SECTION 7: GUI IMPLEMENTATION & SCREENSHOTS
    # =======================================================================
    add_section_heading(doc, "7.", "GUI Implementation & Screenshots (Day 3)", space_before=0, page_break=True)
    add_body(
        doc,
        "The desktop frontend (owned by Person B in 02_bel_Koussai_gui/) connects to PostgreSQL over "
        "psycopg2 using the internship_admin role and separates UI pages, controllers, services, and database "
        "access. Its main modules are:"
    )
    add_bullet(doc, "Login Screen: ", "Authenticates office administrators against the admins table using bcrypt.checkpw() and initializes an authenticated session.")
    add_bullet(doc, "CRUD Management Tabs (3 Core Workspaces): ", "Manage (1) Students & Companies, (2) Internship Offers (with dynamic remaining capacity), and (3) Applications, Internships & Evaluations (handling PostgreSQL trigger and unique-index errors cleanly in UI popups).")
    add_bullet(doc, "Query Dashboard Tab: ", "Auto-parses queries marked with -- [DASHBOARD] Query Title directly from queries.sql (zero-edit handoff contract) and renders results inside sortable tabular widgets.")

    add_sub_heading(doc, "7.1 GUI Screenshot Gallery (To Capture on Day 3)", space_before=6)

    # 3 x 2 clean captioned screenshot placeholder grid
    shots = [
        ("Figure 3 — Login Screen", "[INSERT SCREENSHOT 1:\nreport/screenshots/01_login.png]"),
        ("Figure 4 — Main Navigation & Overview", "[INSERT SCREENSHOT 2:\nreport/screenshots/02_home_overview.png]"),
        ("Figure 5 — Students & Companies CRUD", "[INSERT SCREENSHOT 3:\nreport/screenshots/03_crud_students_companies.png]"),
        ("Figure 6 — Offers & Applications CRUD", "[INSERT SCREENSHOT 4:\nreport/screenshots/04_crud_offers_applications.png]"),
        ("Figure 7 — Internships & Evaluations + Error Popup", "[INSERT SCREENSHOT 5:\nreport/screenshots/05_crud_internships_error.png]"),
        ("Figure 8 — Analytical Query Dashboard", "[INSERT SCREENSHOT 6:\nreport/screenshots/06_query_dashboard.png]"),
    ]
    grid = doc.add_table(rows=3, cols=2)
    grid.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (title, ph) in enumerate(shots):
        r_i, c_i = divmod(idx, 2)
        row = grid.rows[r_i]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:trHeight {nsdecls("w")} w:val="{int(4.1 * 566.929)}" w:hRule="atLeast"/>'))
        set_row_cant_split(row)
        add_caption_card_cell(row.cells[c_i], title, ph)
    set_col_widths(grid, [8.5, 8.5])

    sp_end = doc.add_paragraph()
    sp_end.paragraph_format.space_before = Pt(14)
    add_sub_heading(doc, "Conclusion & Verification Readiness", space_before=4)
    add_body(
        doc,
        "The ENSCS Internship Management System database layer is fully normalized (3NF), seeded with "
        "realistic Algerian cybersecurity data, protected by least-privilege RBAC and bcrypt hashing, "
        "and verified live on PostgreSQL 19 (0 schema/seed/query errors; all 5 negative constraint tests "
        "passing). Remaining Day 3 polish consists solely of pasting the finalized Person B code snippet "
        "and capturing the 6 GUI and 2 psql screenshots into the highlighted boxes above.",
        space_after=4,
    )

    # Save
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT_DOCX)
    print(f"Saved: {OUTPUT_DOCX} ({OUTPUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_report()
