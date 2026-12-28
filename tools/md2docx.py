# -*- coding: utf-8 -*-
"""把 需求规格说明书.md 转换为可直接提交的 .docx
版式对齐《项目开发计划书》：A4，宋体/TNR 小四(12pt)，1.5 倍行距，
首行缩进 2 字符；上下边距 2.54cm、左右 3.17cm；章标题黑体 18pt 居中，
二级标题宋体 14pt 加粗，三级标题宋体 12pt 加粗；题注 10.5pt 加粗居中；
表格表头加粗、不设底纹。宽幅图自动排到横向整页。
"""
import os
import re
import sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DOC_DIR = os.path.abspath(os.path.join(HERE, "..", "docs", "02-需求规格说明书"))
MD = os.path.join(DOC_DIR, "需求规格说明书.md")
OUT = os.path.join(DOC_DIR, "需求规格说明书.docx")
if len(sys.argv) > 1:
    OUT = sys.argv[1]

SONG, HEI, TNR, MONO, KAI = "宋体", "黑体", "Times New Roman", "Consolas", "楷体"
BODY_PT = 12
CAP_PT = 10.5
PORTRAIT_W = 14.66     # cm，A4 左右各 3.17cm 后的可用宽度
LANDSCAPE_W = 23.36    # cm，横向 A4 左右各 3.17cm


def set_font(run, cn=SONG, en=TNR, size=BODY_PT, bold=False, color=None):
    run.font.name = en
    run.font.size = Pt(size)
    run.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), en)
    rFonts.set(qn("w:hAnsi"), en)
    rFonts.set(qn("w:eastAsia"), cn)
    if color:
        run.font.color.rgb = RGBColor(*color)


def para_fmt(p, indent_chars=2.0, space_before=0, space_after=0, line_pt=None,
             mult=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if line_pt is not None:
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(line_pt)
    else:
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = mult
    if indent_chars:
        pPr = p._element.get_or_add_pPr()
        ind = pPr.find(qn("w:ind"))
        if ind is None:
            ind = OxmlElement("w:ind")
            pPr.append(ind)
        ind.set(qn("w:firstLineChars"), str(int(indent_chars * 100)))
        ind.set(qn("w:firstLine"), str(int(BODY_PT * 2 * 20)))  # 2 字符(twips)


def add_rich(p, text, size=BODY_PT, cn=SONG, base_bold=False, color=None):
    for seg in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not seg:
            continue
        if seg.startswith("**") and seg.endswith("**"):
            r = p.add_run(seg[2:-2])
            set_font(r, cn=cn, size=size, bold=True, color=color)
        elif seg.startswith("`") and seg.endswith("`"):
            r = p.add_run(seg[1:-1])
            set_font(r, cn=MONO, en=MONO, size=size - 0.5, bold=base_bold, color=(0x1F, 0x45, 0x7A))
        else:
            r = p.add_run(seg)
            set_font(r, cn=cn, size=size, bold=base_bold, color=color)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)


def mark_row(row, header=False):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    trPr.append(el)
    if header:
        h = OxmlElement("w:tblHeader")
        h.set(qn("w:val"), "true")
        trPr.append(h)


def disp_len(s):
    return sum(2 if ord(c) > 127 else 1 for c in s)


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    p._p.append(fld)


def new_section(doc, landscape):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
        sec.top_margin = sec.bottom_margin = Cm(2.54)
        sec.left_margin = sec.right_margin = Cm(3.17)
    else:
        sec.orientation = WD_ORIENT.PORTRAIT
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.top_margin = sec.bottom_margin = Cm(2.54)
        sec.left_margin = sec.right_margin = Cm(3.17)
    return sec


def build_table(doc, grid, total_cm):
    cols = len(grid[0])
    if cols >= 6:
        fs = 8.5
    elif cols >= 5:
        fs = 9
    elif cols >= 4:
        fs = 9.5
    else:
        fs = 10.5
    # 1) 按内容估算自然宽度（1 单位 ≈ 半个汉字 ≈ 1.5mm @8pt）
    nat = []
    for ci in range(cols):
        mx = max(disp_len(r[ci]) for r in grid) or 1
        nat.append(min(8.0, max(1.55, mx * 0.15 + 0.30)))
    # 2) 超宽时压缩“大列”，保留窄列的最小可读宽度
    over = sum(nat) - total_cm
    if over > 0:
        fixed = sum(w for w in nat if w <= 1.9)
        nflex = len([w for w in nat if w > 1.9])
        flex = sum(w - 1.9 for w in nat if w > 1.9)
        if flex > 0:
            target = max(total_cm - fixed - 1.9 * nflex, flex * 0.30)
            k = target / flex
            nat = [w if w <= 1.9 else 1.9 + (w - 1.9) * k for w in nat]
    else:
        flex = sum(max(w - 1.55, 0.01) for w in nat)
        k = (total_cm - sum(min(w, 1.55) for w in nat)) / flex if flex else 1
        nat = [w if w <= 1.55 else 1.55 + (w - 1.55) * k for w in nat]
    widths = nat

    table = doc.add_table(rows=len(grid), cols=cols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for ri, row in enumerate(grid):
        mark_row(table.rows[ri], header=(ri == 0))
        for ci, txt in enumerate(row):
            cell = table.cell(ri, ci)
            cell.width = Cm(widths[ci])
            cell.text = ""
            p = cell.paragraphs[0]
            short = disp_len(txt) <= 12
            para_fmt(p, indent_chars=0, mult=1.15,
                     align=WD_ALIGN_PARAGRAPH.CENTER if (ri == 0 or short) else WD_ALIGN_PARAGRAPH.LEFT,
                     space_before=1, space_after=1)
            add_rich(p, txt, size=fs, base_bold=(ri == 0))
            # 计划书表格无表头底纹，仅加粗表头
    # 列宽同步（Word 需要每个单元格都设置）
    for ri in range(len(grid)):
        for ci in range(cols):
            table.cell(ri, ci).width = Cm(widths[ci])
    sp = doc.add_paragraph()
    para_fmt(sp, indent_chars=0, line_pt=6)
    return table


def build():
    with open(MD, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = sec.bottom_margin = Cm(2.54)
    sec.left_margin = sec.right_margin = Cm(3.17)
    add_page_number(sec)

    normal = doc.styles["Normal"]
    normal.font.name = TNR
    normal.font.size = Pt(BODY_PT)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

    i, n = 0, len(lines)
    while i < n:
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped or re.fullmatch(r"-{3,}", stripped):
            i += 1
            continue

        # 代码块
        if stripped.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            for bl in buf:
                p = doc.add_paragraph()
                para_fmt(p, indent_chars=0, line_pt=13, space_before=0, space_after=0,
                         align=WD_ALIGN_PARAGRAPH.LEFT)
                p.paragraph_format.left_indent = Cm(0.6)
                r = p.add_run(bl if bl.strip() else " ")
                set_font(r, cn=MONO, en=MONO, size=9, color=(0x2B, 0x2B, 0x2B))
            continue

        # 表格
        if stripped.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            rows = [r for r in rows if not re.match(r"^\|[\s:\-|]+\|$", r)]
            grid = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            if not grid:
                continue
            cols = max(len(r) for r in grid)
            grid = [r + [""] * (cols - len(r)) for r in grid]
            build_table(doc, grid, PORTRAIT_W)
            continue

        # 图片
        m = re.match(r"^!\[(.*?)\]\((.*?)\)\s*$", stripped)
        if m:
            cap, path = m.group(1), m.group(2)
            img = os.path.join(DOC_DIR, path)
            if os.path.exists(img):
                im = Image.open(img)
                iw, ih = im.size
                ratio = iw / ih
                wide = ratio >= 1.2 and iw >= 1500
                if wide:
                    new_section(doc, landscape=True)
                    width_cm = LANDSCAPE_W
                    max_h = 14.6
                else:
                    width_cm = PORTRAIT_W
                    max_h = 22.5
                pic_h = width_cm / ratio
                p = doc.add_paragraph()
                para_fmt(p, indent_chars=0, space_before=0, space_after=2,
                         align=WD_ALIGN_PARAGRAPH.CENTER)
                p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                p.paragraph_format.keep_with_next = True
                if pic_h > max_h:
                    p.add_run().add_picture(img, height=Cm(max_h))
                else:
                    p.add_run().add_picture(img, width=Cm(width_cm))
                cp = doc.add_paragraph()
                para_fmt(cp, indent_chars=0, line_pt=14, space_before=0, space_after=0,
                         align=WD_ALIGN_PARAGRAPH.CENTER)
                r = cp.add_run(cap)
                set_font(r, cn=SONG, size=CAP_PT, bold=True)
                if wide:
                    new_section(doc, landscape=False)
            i += 1
            continue

        # 标题
        if stripped.startswith("#"):
            lvl = len(stripped) - len(stripped.lstrip("#"))
            txt = stripped[lvl:].strip()
            h = doc.add_paragraph()
            if lvl == 1:
                para_fmt(h, indent_chars=0, line_pt=30, space_before=6, space_after=12,
                         align=WD_ALIGN_PARAGRAPH.CENTER)
                set_font(h.add_run(txt), cn=HEI, size=18, bold=True)
            elif lvl == 2:
                para_fmt(h, indent_chars=0, mult=1.3, space_before=12, space_after=6,
                         align=WD_ALIGN_PARAGRAPH.LEFT)
                set_font(h.add_run(txt), cn=SONG, size=14, bold=True)
            elif lvl == 3:
                para_fmt(h, indent_chars=0, mult=1.3, space_before=8, space_after=4,
                         align=WD_ALIGN_PARAGRAPH.LEFT)
                set_font(h.add_run(txt), cn=SONG, size=12, bold=True)
            else:
                para_fmt(h, indent_chars=0, mult=1.3, space_before=6, space_after=3,
                         align=WD_ALIGN_PARAGRAPH.LEFT)
                set_font(h.add_run(txt), cn=SONG, size=12, bold=True)
            i += 1
            continue

        # 表题（**表 2-1 ...**）
        if re.match(r"^\*\*表\s*\d+-\d+", stripped):
            p = doc.add_paragraph()
            para_fmt(p, indent_chars=0, line_pt=14, space_before=8, space_after=3,
                     align=WD_ALIGN_PARAGRAPH.CENTER)
            add_rich(p, stripped.strip("*"), size=CAP_PT, base_bold=True)
            i += 1
            continue

        # 引用
        if stripped.startswith(">"):
            p = doc.add_paragraph()
            para_fmt(p, indent_chars=0, mult=1.3, space_before=4, space_after=4)
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.right_indent = Cm(0.6)
            add_rich(p, stripped.lstrip("> ").strip(), size=BODY_PT, cn=KAI,
                     color=(0x39, 0x43, 0x4F))
            i += 1
            continue

        # 无序列表
        if stripped.startswith("- "):
            p = doc.add_paragraph()
            para_fmt(p, indent_chars=0)
            p.paragraph_format.left_indent = Cm(1.15)
            p.paragraph_format.first_line_indent = Cm(-0.45)
            r = p.add_run("· ")
            set_font(r, size=BODY_PT, bold=True, color=(0x2F, 0x55, 0x97))
            add_rich(p, stripped[2:])
            i += 1
            continue

        # 有序列表
        m = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m:
            p = doc.add_paragraph()
            para_fmt(p, indent_chars=0)
            p.paragraph_format.left_indent = Cm(1.15)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            r = p.add_run(m.group(1) + ". ")
            set_font(r, size=BODY_PT, bold=True, color=(0x2F, 0x55, 0x97))
            add_rich(p, m.group(2))
            i += 1
            continue

        # 正文
        p = doc.add_paragraph()
        para_fmt(p, indent_chars=2)
        add_rich(p, stripped)
        i += 1

    doc.save(OUT)
    print("saved:", OUT)


if __name__ == "__main__":
    build()
