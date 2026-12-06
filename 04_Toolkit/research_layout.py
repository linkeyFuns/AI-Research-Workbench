"""Editable SVG and PowerPoint layouts for the conversational workbench."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import ceil
from pathlib import Path
import re
import xml.etree.ElementTree as ET


SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)
INK = "#202020"
BLUE = "#2d4f70"
MUTED = "#505050"
PALE = "#f0f4f7"
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")


@dataclass(frozen=True)
class Artwork:
    svg: Path | None
    png: Path | None
    caption: str
    source: str = ""

    @property
    def credit(self):
        return " · ".join(part for part in (self.caption, self.source) if part)


def font_family(text: str):
    return installed_font(bool(CJK.search(text)))


@lru_cache
def installed_font(needs_cjk):
    from matplotlib.font_manager import findfont

    candidates = (
        ("Microsoft YaHei", "Noto Sans CJK SC", "SimHei", "Arial Unicode MS")
        if needs_cjk
        else ("Arial", "DejaVu Sans")
    )
    for name in candidates:
        try:
            findfont(name, fallback_to_default=False)
            return name
        except ValueError:
            continue
    raise ValueError("No matching CJK font installed. Install Microsoft YaHei or Noto Sans CJK SC.")


@lru_cache
def measurement_font(family, size, bold):
    from matplotlib.font_manager import FontProperties, findfont
    from PIL import ImageFont

    path = findfont(FontProperties(family=[family], weight="bold" if bold else "normal"))
    return ImageFont.truetype(path, max(1, round(size * 3)))


def wrapped(text, width, size, family, bold=False):
    """Measure each line. Split unspaced CJK and exceptionally long tokens."""
    font = measurement_font(family, size, bold)
    lines = []
    for paragraph in text.splitlines() or [""]:
        current = ""
        tokens = re.findall(r"\s+|[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af][，。；：！？、）】》]*|[^\s\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]+", paragraph)
        for token in tokens:
            if font.getlength((current + token).rstrip()) <= width * 3:
                current += token
                continue
            if current.strip():
                lines.append(current.rstrip())
                current = ""
            token = token.lstrip()
            if font.getlength(token) <= width * 3:
                current = token
            else:
                for character in token:
                    if current and font.getlength(current + character) > width * 3:
                        lines.append(current)
                        current = ""
                    current += character
        lines.append(current.rstrip())
    return lines


def part(parent, tag, **attributes):
    return ET.SubElement(parent, f"{{{SVG}}}{tag}", {key.replace("_", "-"): str(value) for key, value in attributes.items()})


def canvas(width, height, physical_width=None, physical_height=None):
    root = ET.Element(f"{{{SVG}}}svg", {
        "viewBox": f"0 0 {width} {height}",
        "width": f"{physical_width:g}mm" if physical_width else str(width),
        "height": f"{physical_height:g}mm" if physical_height else str(height),
    })
    part(root, "rect", width=width, height=height, fill="white")
    return root


def svg_lines(parent, lines, x, y, size, family, *, bold=False, color=INK, anchor="start"):
    # One editable text object per paragraph, with a positioned span for each line.
    node = part(parent, "text", x=x, y=y + size, fill=color, font_size=size,
                font_family=family, font_weight="bold" if bold else "normal", text_anchor=anchor)
    for index, line in enumerate(lines):
        part(node, "tspan", x=x, y=y + size + index * size * 1.35).text = line
    return len(lines) * size * 1.35


def svg_save(root, path):
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def embed_svg(parent, source, prefix, x, y, width, height):
    """Keep component artwork editable and give repeated SVG IDs independent namespaces."""
    figure = ET.parse(source).getroot()
    if figure.tag != f"{{{SVG}}}svg" or not figure.get("viewBox"):
        raise ValueError(f"{source.name} must be an SVG with a viewBox")
    ids = {element.get("id"): prefix + element.get("id") for element in figure.iter() if element.get("id")}
    urls = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)")

    def replace_url(match):
        target = match.group(2)
        if not target.startswith("#") or target[1:] not in ids:
            raise ValueError("SVG artwork must use local references. Supply a self-contained SVG.")
        return "url(#" + ids[target[1:]] + ")"

    for node in figure.iter():
        tag = node.tag.rsplit("}", 1)[-1]
        if tag in {"script", "foreignObject"}:
            raise ValueError(f"Unsupported element in SVG artwork: {tag}")
        for key, value in node.attrib.copy().items():
            attribute = key.rsplit("}", 1)[-1]
            if attribute.startswith("on"):
                raise ValueError(f"Unsupported attribute in SVG artwork: {attribute}")
            if attribute == "id":
                value = ids[value]
            elif attribute == "href":
                if value.startswith("#") and value[1:] in ids:
                    value = "#" + ids[value[1:]]
                elif tag != "image" or not value.startswith(("data:image/png;base64,", "data:image/jpeg;base64,")):
                    raise ValueError("SVG artwork must use local references. Supply a self-contained SVG.")
            elif attribute in {"aria-labelledby", "aria-describedby"}:
                value = " ".join(ids.get(token, token) for token in value.split())
            node.set(key, urls.sub(replace_url, value))
        if tag == "style" and node.text:
            if "@" in node.text or "#" in urls.sub("", node.text).split("{")[0]:
                raise ValueError("Use inline styling for SVG artwork with CSS imports or ID selectors.")
            node.text = urls.sub(replace_url, node.text)
    figure.attrib.update(x=str(x), y=str(y), width=str(width), height=str(height),
                         preserveAspectRatio="xMidYMid meet")
    parent.append(figure)


def artwork_on_svg(root, asset, prefix, x, y, width, height):
    if asset.svg:
        embed_svg(root, asset.svg, prefix, x, y, width, height)
        return
    if asset.png:
        from base64 import b64encode

        image = part(root, "image", x=x, y=y, width=width, height=height, preserveAspectRatio="xMidYMid meet")
        image.set(f"{{{XLINK}}}href", "data:image/png;base64," + b64encode(asset.png.read_bytes()).decode("ascii"))


def artwork_height(asset, width):
    if asset.svg:
        view_box = ET.parse(asset.svg).getroot().attrib.get("viewBox", "").replace(",", " ").split()
        if len(view_box) == 4:
            box_width, box_height = float(view_box[2]), float(view_box[3])
            if box_width > 0 and box_height > 0:
                return width * box_height / box_width
        raise ValueError("SVG artwork needs a viewBox with positive dimensions.")
    if asset.png:
        from PIL import Image

        with Image.open(asset.png) as image:
            return width * image.height / image.width
    return 65


def diagram(path, kind, title, nodes, edges, family, width_mm):
    if not nodes or len({node["id"] for node in nodes}) != len(nodes):
        raise ValueError("Diagram nodes must have distinct IDs")
    columns = max(1, min(3, ceil(len(nodes) ** 0.5)))
    slots = {}
    occupied = set()
    for index, node in enumerate(nodes):
        col, row = node.get("column", index % columns), node.get("row", index // columns)
        if any(type(value) is not int or not 0 <= value < 12 for value in (col, row)):
            raise ValueError("Diagram row and column must be integers from 0 to 11")
        if (col, row) in occupied:
            raise ValueError("Diagram nodes cannot share a row and column")
        occupied.add((col, row))
        slots[node["id"]] = (col, row)
    if any(edge["from"] not in slots or edge["to"] not in slots or edge["from"] == edge["to"] for edge in edges):
        raise ValueError("Each diagram edge needs two distinct, existing node IDs")
    max_col = max(col for col, _ in occupied)
    max_row = max(row for _, row in occupied)
    width = 275 + 290 * max_col
    headings = wrapped(title, width - 36, 20, family, True)
    top = 44 + len(headings) * 27
    labels = {node["id"]: wrapped(node["label"], 188, 17, family) for node in nodes}
    box_height = max(62, 24 + max(map(len, labels.values())) * 24)
    spacing = box_height + 76
    height = top + max_row * spacing + box_height + 37
    root = canvas(width, height, width_mm, width_mm * height / width)
    part(root, "title").text = title
    svg_lines(root, headings, 18, 9, 20, family, bold=True, color=BLUE)
    defs = part(root, "defs")
    arrow = part(defs, "marker", id="arrow", markerWidth=9, markerHeight=9, refX=7, refY=4.5, orient="auto")
    part(arrow, "path", d="M0,0 L8,4.5 L0,9 z", fill=BLUE)
    points = {key: (137.5 + col * 290, top + box_height / 2 + row * spacing) for key, (col, row) in slots.items()}
    for edge in edges:
        x, y = points[edge["from"]]
        tx, ty = points[edge["to"]]
        dx, dy = tx - x, ty - y
        fraction = min(106 / abs(dx) if dx else float("inf"), (box_height / 2) / abs(dy) if dy else float("inf"))
        attrs = {"marker_end": "url(#arrow)"} if edge.get("directed", True) else {}
        part(root, "line", x1=x + dx * fraction, y1=y + dy * fraction,
             x2=tx - dx * fraction, y2=ty - dy * fraction, stroke=BLUE, stroke_width=1.5, **attrs)
        if edge.get("label"):
            lines = wrapped(edge["label"], 74 if y == ty else 150, 11, family)
            label_x = (x + tx) / 2 + (13 if x == tx else 0)
            label_y = (y + ty) / 2 - len(lines) * 15 - 3
            back_width = 80 if y == ty else 156
            part(root, "rect", x=label_x if x == tx else label_x - back_width / 2,
                 y=label_y, width=back_width, height=len(lines) * 15, fill="white")
            svg_lines(root, lines, label_x, label_y, 11, family, anchor="start" if x == tx else "middle")
    for node in nodes:
        x, y = points[node["id"]]
        radius = 0 if kind == "device" else 7
        part(root, "rect", x=x - 106, y=y - box_height / 2, width=212, height=box_height,
             rx=radius, fill=PALE, stroke=BLUE, stroke_width=1.5)
        lines = labels[node["id"]]
        svg_lines(root, lines, x, y - len(lines) * 17 * 1.35 / 2, 17, family, anchor="middle")
    svg_save(root, path)


def composite(path, assets, family, width_mm, columns):
    if not assets or type(columns) is not int or not 1 <= columns <= 3:
        raise ValueError("Combination figures need panel IDs and one to three columns")
    columns = min(columns, len(assets))
    width, cell, panel_height, margin = 460 * columns + 32, 460, 320, 16
    captions = [wrapped(asset.credit, cell - 30, 12, family) for asset in assets]
    rows = [max(1, *(len(lines) for lines in captions[start:start + columns]))
            for start in range(0, len(assets), columns)]
    row_heights = [panel_height + 49 + 17 * count for count in rows]
    height = sum(row_heights) + margin * 2
    root = canvas(width, height, width_mm, width_mm * height / width)
    for index, asset in enumerate(assets):
        row, col = divmod(index, columns)
        x, y = margin + col * cell, margin + sum(row_heights[:row])
        label = chr(ord("A") + index) if index < 26 else str(index + 1)
        svg_lines(root, [label], x + 7, y, 18, family, bold=True, color=BLUE)
        artwork_on_svg(root, asset, f"panel{index}-", x + 7, y + 28, cell - 18, panel_height)
        svg_lines(root, captions[index], x + 7, y + panel_height + 33, 12, family)
    svg_save(root, path)


def poster(path, title, authors, sections, art, family, width_mm, height_mm, *, font_scale=1):
    width, height, margin = 1000, round(height_mm / width_mm * 1000), 54
    root = canvas(width, height, width_mm, height_mm)
    part(root, "title").text = title
    content_width = width - 2 * margin
    title_size, heading_size, body_size = (size * font_scale for size in (38, 22, 16))
    y = margin
    y += svg_lines(root, wrapped(title, content_width, title_size, family, True), margin, y, title_size, family, bold=True, color=BLUE) + 12
    if authors:
        y += svg_lines(root, wrapped(authors, content_width, body_size, family), margin, y, body_size, family, color=MUTED) + 12
    part(root, "line", x1=margin, x2=width - margin, y1=y, y2=y, stroke=BLUE, stroke_width=3)
    y += 26
    content_top = y
    step = 16
    text_width = content_width if not art else content_width * 0.42
    for heading, paragraphs in sections:
        y += svg_lines(root, wrapped(heading, text_width, heading_size, family, True), margin, y, heading_size, family, bold=True, color=BLUE) + 5
        for paragraph in paragraphs:
            y += svg_lines(root, wrapped(paragraph, text_width, body_size, family), margin, y, body_size, family) + 6
        y += step
    if art:
        art_x = margin + text_width + 38
        art_width = width - margin - art_x
        art_y = content_top
        credits = [wrapped(asset.credit, art_width, body_size * 0.84, family) for asset in art]
        credit_height = sum(len(lines) * body_size * 0.84 * 1.35 + 28 for lines in credits)
        natural = [artwork_height(asset, art_width) for asset in art]
        remaining = height - margin - art_y - credit_height
        scale = min(1, remaining / sum(natural))
        if remaining < 60 * len(art) or scale < 0.35:
            raise ValueError("Poster figures do not fit. Reduce the number of figures or use a larger aspect ratio.")
        for index, asset in enumerate(art):
            row_height = natural[index] * scale
            artwork_on_svg(root, asset, f"poster{index}-", art_x, art_y, art_width, row_height)
            art_y += row_height + 5
            art_y += svg_lines(root, credits[index], art_x, art_y, body_size * 0.84, family, color=MUTED) + 23
        y = max(y, art_y - 23)
    if y > height - margin:
        raise ValueError("Poster copy does not fit. Shorten the sections or adjust the aspect ratio.")
    svg_save(root, path)


def presentation(path, title, authors, slides, *, template, family, zh):
    from PIL import Image
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.exc import PackageNotFoundError
    from pptx.oxml.xmlchemy import OxmlElement
    from pptx.enum.shapes import MSO_SHAPE, PP_PLACEHOLDER
    from pptx.util import Pt

    try:
        deck = Presentation(template) if template else Presentation()
    except PackageNotFoundError as exc:
        raise ValueError("The supplied template could not be opened as a PPTX.") from exc
    if not template:
        deck.slide_width, deck.slide_height = Pt(960), Pt(540)
    blank = next((layout for layout in deck.slide_layouts if all(
        ph.placeholder_format.type in {PP_PLACEHOLDER.DATE, PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.SLIDE_NUMBER}
        for ph in layout.placeholders
    )), None)
    if blank is None or len(deck.slides):
        raise ValueError("The PPTX template must be an empty deck with a blank slide layout.")
    width, height = deck.slide_width.pt, deck.slide_height.pt
    margin = width * 0.061
    wide = width - 2 * margin
    base = min(width / 960, height / 540)
    font = None if template else family

    def style(paragraph, size, *, bold=False, muted=False):
        paragraph.font.size = Pt(size)
        paragraph.font.bold = bold
        if font:
            paragraph.font.name = font
            props = paragraph._p.get_or_add_pPr().get_or_add_defRPr()
            east_asian = OxmlElement("a:ea")
            east_asian.set("typeface", font)
            props.append(east_asian)
        if not template:
            paragraph.font.color.rgb = RGBColor.from_string((MUTED if muted else BLUE if bold else INK)[1:])

    def textbox(slide, text, x, y, w, size, *, bold=False, muted=False):
        if not text:
            return y
        lines = wrapped(text, w * 0.98, size, family, bold)
        line_height = size * 1.39
        box = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(line_height * len(lines) + 2))
        frame = box.text_frame
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
        frame.word_wrap = False
        for index, line in enumerate(lines):
            p = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
            p.text = line
            p.line_spacing = Pt(line_height)
            p.space_after = Pt(0)
            style(p, size, bold=bold, muted=muted)
        return y + line_height * len(lines) + 2

    def start(heading, continued=False):
        slide = deck.slides.add_slide(blank)
        if continued:
            heading += "（续）" if zh else " (continued)"
        text_bottom = textbox(slide, heading, margin, height * 0.085, wide, 32 * base, bold=True)
        if text_bottom > height * 0.36:
            raise ValueError("Slide title does not fit. Shorten the heading.")
        if not template:
            line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(margin), Pt(text_bottom + 10 * base), Pt(84 * base), Pt(2 * base))
            line.fill.solid()
            line.fill.fore_color.rgb = RGBColor.from_string(BLUE[1:])
            line.line.fill.background()
        return slide, text_bottom + 35 * base

    cover = deck.slides.add_slide(blank)
    y = textbox(cover, title, margin, height * 0.29, wide, 42 * base, bold=True)
    if textbox(cover, authors, margin, y + 23 * base, wide, 20 * base, muted=True) > height * 0.93:
        raise ValueError("Cover title and attribution do not fit.")
    limit = height * 0.91
    for entry in slides:
        heading, notes = entry["title"], entry.get("notes", "")
        slide, y = start(heading)

        def new_page():
            nonlocal slide, y
            slide, y = start(heading, continued=True)
            slide.notes_slide.notes_text_frame.text = notes

        slide.notes_slide.notes_text_frame.text = notes
        size = 21 * base
        for bullet in entry.get("bullets", []):
            lines = wrapped("• " + bullet, wide * 0.965, size, family)
            for line in lines:
                if y + size * 1.39 + 3 > limit:
                    new_page()
                y = textbox(slide, line, margin, y, wide, size)
            y += 10 * base
        table = entry.get("table")
        if table:
            columns = len(table[0])
            if not 1 <= columns <= 6 or any(len(row) != columns for row in table):
                raise ValueError("Use a rectangular table with at most six columns.")
            if y > height * 0.40:
                new_page()
            row_width = wide / columns - 17 * base
            table_size = 15 * base
            row_heights = [max(32 * base, (max(len(wrapped(cell, row_width, table_size, family)) for cell in row) * 19 + 15) * base) for row in table]
            first = 1
            while first < len(table) or first == 1:
                indices = [0]
                room = limit - y - row_heights[0]
                while first < len(table) and room >= row_heights[first]:
                    indices.append(first)
                    room -= row_heights[first]
                    first += 1
                if room < 0 or (len(indices) == 1 and first < len(table)):
                    raise ValueError("A table row does not fit. Shorten cell text.")
                grid = slide.shapes.add_table(len(indices), columns, Pt(margin), Pt(y), Pt(wide), Pt(sum(row_heights[i] for i in indices))).table
                for row_index, source_index in enumerate(indices):
                    grid.rows[row_index].height = Pt(row_heights[source_index])
                    for col, value in enumerate(table[source_index]):
                        cell = grid.cell(row_index, col)
                        cell.text = value
                        if not template:
                            cell.fill.solid()
                            cell.fill.fore_color.rgb = RGBColor.from_string("E5EDF3" if row_index == 0 else "F6F8FA")
                        style(cell.text_frame.paragraphs[0], table_size, bold=row_index == 0)
                y += sum(row_heights[i] for i in indices) + 18 * base
                if first >= len(table):
                    break
                new_page()
        for asset in entry.get("art", []):
            if y > height * 0.47:
                new_page()
            caption_size = 12 * base
            credit = wrapped(asset.credit, wide * 0.96, caption_size, family)
            picture_height = limit - y - len(credit) * caption_size * 1.39 - 17 * base
            if picture_height < height * 0.17:
                raise ValueError("Figure or its caption does not fit on the slide.")
            if asset.png:
                with Image.open(asset.png) as image:
                    scale = min(wide / image.width, picture_height / image.height)
                    image_width, image_height = image.width * scale, image.height * scale
                slide.shapes.add_picture(str(asset.png), Pt((width - image_width) / 2), Pt(y),
                                         width=Pt(image_width), height=Pt(image_height))
                y += image_height + 8 * base
            y = textbox(slide, "\n".join(credit), margin, y, wide, caption_size, muted=True) + 10 * base
    deck.save(path)
