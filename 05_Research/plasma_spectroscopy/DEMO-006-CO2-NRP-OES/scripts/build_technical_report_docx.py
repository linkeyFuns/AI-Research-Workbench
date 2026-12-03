"""Build an editable Word copy of the adjacent technical-report Markdown.

Requires python-docx. The Markdown file remains the content source of truth.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Cm, Pt, RGBColor

CASE = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = CASE / "technical_report_v1.md"
DEFAULT_OUTPUT = CASE / "technical_report_v1_1.docx"
INLINE = re.compile(r"(\[[^\]]+\]\([^)]+\)|`[^`]+`|\*\*.+?\*\*|\*[^*]+\*)")


def set_font(run, size=12, font="Times New Roman", east_asia="SimSun", bold=None, italic=None):
    run.font.name = font
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), east_asia)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_link(paragraph, label, url):
    relation = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relation)
    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1F4E79")
    props.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    props.append(underline)
    run.append(props)
    text = OxmlElement("w:t")
    text.text = label
    run.append(text)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_inline(paragraph, text, size=12):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("[") and "](" in part and part.endswith(")"):
            label, url = part[1:-1].split("](", 1)
            add_link(paragraph, label, url[:-1])
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            set_font(run, size=max(size - 1, 8), font="Consolas")
        elif part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            set_font(run, size=size, bold=True)
        elif part.startswith("*") and part.endswith("*"):
            run = paragraph.add_run(part[1:-1])
            set_font(run, size=size, italic=True)
        else:
            run = paragraph.add_run(part)
            set_font(run, size=size)


def set_cell_fill(cell, color):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(shd)


def add_table(doc, rows, table_number):
    column_count = len(rows[0])
    table = doc.add_table(rows=len(rows), cols=column_count)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    if column_count == 2:
        widths = [Cm(3.2), Cm(13.8)]
    elif column_count == 5:
        widths = [Cm(1.2), Cm(2.4), Cm(4.8), Cm(3.4), Cm(5.0)]
    elif column_count == 4:
        widths = [Cm(1.4), Cm(5.0), Cm(5.0), Cm(5.4)]
    elif table_number == 2:
        widths = [Cm(2.4), Cm(7.4), Cm(7.2)]
    else:
        widths = [Cm(1.1), Cm(9.6), Cm(6.3)]
    for column, width in zip(table.columns, widths):
        column.width = width
    for r_index, values in enumerate(rows):
        row = table.rows[r_index]
        tr_pr = row._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
        if r_index == 0:
            tbl_header = OxmlElement("w:tblHeader")
            tbl_header.set(qn("w:val"), "true")
            tr_pr.append(tbl_header)
        for c_index, value in enumerate(values):
            cell = row.cells[c_index]
            cell.width = widths[c_index]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            if r_index == 0:
                set_cell_fill(cell, "E8EDF2")
            cell.text = ""
            para = cell.paragraphs[0]
            para.paragraph_format.space_after = Pt(2)
            para.paragraph_format.line_spacing = 1.0
            add_inline(para, value, size=9.5)
            if r_index == 0:
                for run in para.runs:
                    run.bold = True
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def parse_table(lines):
    result = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        result.append(cells)
    return result


def build(
    source: Path,
    destination: Path,
    footer_label: str = "DEMO-006-TR-001 · 内部示例",
    document_title: str = "DEMO-006 O I 777 nm 三重线公开数据分析记录",
    document_subject: str = "科研技术报告模板填充示例；公开数据，不代表用户实验",
    keywords: str = "科研技术报告; DEMO-006; OES; 公开数据",
):
    text = source.read_text(encoding="utf-8")
    if text.startswith("---\n"):
        text = text.split("---", 2)[2]
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.top_margin = section.bottom_margin = Cm(1.8)
    section.left_margin = section.right_margin = Cm(1.8)
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.08
    normal.paragraph_format.space_after = Pt(5)
    for style_name, size in (("Title", 19), ("Heading 1", 15), ("Heading 2", 13)):
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "SimHei")
        style.font.size = Pt(size)
        style.font.bold = style_name != "Title"
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(8 if style_name != "Title" else 0)
        style.paragraph_format.space_after = Pt(5)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.LEFT
    label = footer.add_run(footer_label)
    set_font(label, size=8)
    footer.paragraph_format.tab_stops.add_tab_stop(Cm(17.4), WD_TAB_ALIGNMENT.RIGHT)
    footer.add_run("\t")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)

    lines = text.splitlines()
    paragraph_lines = []
    table_number = 0

    def flush():
        nonlocal paragraph_lines
        if paragraph_lines:
            para = doc.add_paragraph()
            add_inline(para, " ".join(x.strip() for x in paragraph_lines))
            paragraph_lines = []

    index = 0
    while index < len(lines):
        line = lines[index].rstrip()
        if not line.strip():
            flush()
            index += 1
            continue
        if line.lstrip().startswith("|"):
            flush()
            block = []
            while index < len(lines) and lines[index].lstrip().startswith("|"):
                block.append(lines[index].rstrip())
                index += 1
            rows = parse_table(block)
            if not rows or any(len(row) != len(rows[0]) for row in rows):
                raise ValueError(f"Inconsistent table columns near line {index}")
            if len(rows[0]) not in (2, 3, 4, 5):
                raise ValueError(f"Expected a two- to five-column table near line {index}")
            table_number += 1
            add_table(doc, rows, table_number)
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading:
            flush()
            level = len(heading.group(1))
            style = "Title" if level == 1 else ("Heading 1" if level == 2 else "Heading 2")
            para = doc.add_paragraph(style=style)
            add_inline(para, heading.group(2), size={1: 19, 2: 15, 3: 13}[level])
            index += 1
            continue
        numbered = re.match(r"^\s*\d+\.\s+(.*)$", line)
        bullet = re.match(r"^\s*-\s+(.*)$", line)
        if numbered or bullet:
            flush()
            para = doc.add_paragraph(style="List Number" if numbered else "List Bullet")
            para.paragraph_format.space_after = Pt(3)
            add_inline(para, (numbered or bullet).group(1))
            index += 1
            continue
        paragraph_lines.append(line)
        index += 1
    flush()

    doc.core_properties.title = document_title
    doc.core_properties.subject = document_subject
    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.core_properties.keywords = keywords
    destination.parent.mkdir(parents=True, exist_ok=True)
    doc.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--footer-label", default="DEMO-006-TR-001 · 内部示例")
    parser.add_argument("--title", default="DEMO-006 O I 777 nm 三重线公开数据分析记录")
    parser.add_argument("--subject", default="科研技术报告模板填充示例；公开数据，不代表用户实验")
    parser.add_argument("--keywords", default="科研技术报告; DEMO-006; OES; 公开数据")
    args = parser.parse_args()
    build(args.input, args.output, args.footer_label, args.title, args.subject, args.keywords)
    print(args.output.resolve())
