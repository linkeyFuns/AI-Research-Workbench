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
class Theme:
    name: str
    label: str
    primary: str
    accent: str
    secondary: str
    ink: str
    muted: str
    surface: str
    background: str
    palette: tuple[str, ...]
    cmap: str


THEMES = {
    "submission": Theme(
        "submission", "简洁投稿", "#24476B", "#148A8A", "#71849A", "#202A35", "#596674",
        "#F1F5F8", "#FFFFFF", ("#24476B", "#148A8A", "#B36B32", "#6F5A91", "#75823B", "#527C91"), "cividis",
    ),
    "modern": Theme(
        "modern", "现代汇报", "#176B87", "#E76F51", "#2A9D8F", "#17313B", "#536A72",
        "#EDF6F5", "#FFFFFF", ("#176B87", "#E76F51", "#2A9D8F", "#735DA8", "#D49A26", "#547A54"), "viridis",
    ),
    "classic": Theme(
        "classic", "经典学术", "#2D4F70", "#B68D40", "#5B738A", "#202020", "#505050",
        "#F0F4F7", "#FFFFFF", ("#204A70", "#B45F22", "#167A70", "#79568C", "#A47C18", "#526777"), "plasma",
    ),
}


def resolve_theme(name="auto", purpose=""):
    """Pick a reusable theme from the request purpose, unless one is explicit."""
    aliases = {
        "简洁投稿": "submission", "投稿": "submission", "journal": "submission", "submission": "submission",
        "现代汇报": "modern", "汇报": "modern", "现代": "modern", "modern": "modern", "presentation": "modern",
        "经典学术": "classic", "学术": "classic", "classic": "classic",
    }
    if name is None:
        name = "auto"
    if not isinstance(name, str):
        raise ValueError("Theme must be a string: auto, submission, modern, or classic.")
    name = name.strip().lower()
    if name != "auto":
        selected = aliases.get(name)
        if selected is None:
            raise ValueError(f"Unknown theme: {name}. Choose auto, submission, modern, or classic.")
        return THEMES[selected]
    text = str(purpose).lower()
    if any(token in text for token in ("投稿", "期刊", "论文", "journal", "manuscript", "publication")):
        return THEMES["submission"]
    if any(token in text for token in ("组会", "汇报", "答辩", "会议", "presentation", "meeting", "defense", "conference")):
        return THEMES["modern"]
    return THEMES["classic"]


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


def canvas(width, height, physical_width=None, physical_height=None, *, theme=None):
    theme = theme or THEMES["classic"]
    root = ET.Element(f"{{{SVG}}}svg", {
        "viewBox": f"0 0 {width} {height}",
        "width": f"{physical_width:g}mm" if physical_width else str(width),
        "height": f"{physical_height:g}mm" if physical_height else str(height),
        "data-theme": theme.name,
    })
    part(root, "rect", width=width, height=height, fill=theme.background)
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


def resolve_slide_layout(name="auto", entry=None):
    entry = entry or {}
    allowed = {"content", "section", "result", "figure_text", "comparison", "process", "summary",
               "agenda", "three_column", "timeline", "metric", "takeaway"}
    if name not in (None, "", "auto"):
        if not isinstance(name, str):
            raise ValueError("Slide layout must be a string.")
        if name not in allowed:
            raise ValueError(f"Unknown slide layout: {name}")
        return name
    if entry.get("steps"):
        return "process"
    if entry.get("left") is not None and entry.get("right") is not None:
        return "comparison"
    if entry.get("figures") and (entry.get("bullets") or entry.get("key_result")):
        return "figure_text"
    if entry.get("key_result"):
        return "result"
    title = str(entry.get("title", ""))
    if any(token in title for token in ("总结", "结论", "Summary", "Conclusion")):
        return "summary"
    return "content"


def resolve_poster_layout(name="auto", title=""):
    aliases = {"classic_three_column": "three_column", "classic": "three_column"}
    allowed = {"three_column", "graphical_abstract", "story"}
    if name in (None, "", "auto"):
        return "graphical_abstract" if any(token in str(title).lower() for token in ("图文摘要", "graphical abstract")) else "three_column"
    if not isinstance(name, str):
        raise ValueError("Poster layout must be a string.")
    name = aliases.get(name, name)
    if name not in allowed:
        raise ValueError(f"Unknown poster layout: {name}")
    return name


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


def diagram(path, kind, title, nodes, edges, family, width_mm, *, theme=None):
    theme = theme or THEMES["classic"]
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
    root = canvas(width, height, width_mm, width_mm * height / width, theme=theme)
    part(root, "title").text = title
    svg_lines(root, headings, 18, 9, 20, family, bold=True, color=theme.primary)
    defs = part(root, "defs")
    arrow = part(defs, "marker", id="arrow", markerWidth=9, markerHeight=9, refX=7, refY=4.5, orient="auto")
    part(arrow, "path", d="M0,0 L8,4.5 L0,9 z", fill=theme.primary)
    points = {key: (137.5 + col * 290, top + box_height / 2 + row * spacing) for key, (col, row) in slots.items()}
    for edge in edges:
        x, y = points[edge["from"]]
        tx, ty = points[edge["to"]]
        dx, dy = tx - x, ty - y
        fraction = min(106 / abs(dx) if dx else float("inf"), (box_height / 2) / abs(dy) if dy else float("inf"))
        attrs = {"marker_end": "url(#arrow)"} if edge.get("directed", True) else {}
        part(root, "line", x1=x + dx * fraction, y1=y + dy * fraction,
             x2=tx - dx * fraction, y2=ty - dy * fraction, stroke=theme.primary, stroke_width=1.5, **attrs)
        if edge.get("label"):
            lines = wrapped(edge["label"], 74 if y == ty else 150, 11, family)
            label_x = (x + tx) / 2 + (13 if x == tx else 0)
            label_y = (y + ty) / 2 - len(lines) * 15 - 3
            back_width = 80 if y == ty else 156
            part(root, "rect", x=label_x if x == tx else label_x - back_width / 2,
                 y=label_y, width=back_width, height=len(lines) * 15, fill=theme.background)
            svg_lines(root, lines, label_x, label_y, 11, family, anchor="start" if x == tx else "middle")
    for node in nodes:
        x, y = points[node["id"]]
        radius = 0 if kind == "device" else 7
        part(root, "rect", x=x - 106, y=y - box_height / 2, width=212, height=box_height,
             rx=radius, fill=theme.surface, stroke=theme.primary, stroke_width=1.5)
        lines = labels[node["id"]]
        svg_lines(root, lines, x, y - len(lines) * 17 * 1.35 / 2, 17, family, anchor="middle")
    svg_save(root, path)


def composite(path, assets, family, width_mm, columns, *, theme=None):
    theme = theme or THEMES["classic"]
    if not assets or type(columns) is not int or not 1 <= columns <= 3:
        raise ValueError("Combination figures need panel IDs and one to three columns")
    columns = min(columns, len(assets))
    width, cell, panel_height, margin = 460 * columns + 32, 460, 320, 16
    captions = [wrapped(asset.credit, cell - 30, 12, family) for asset in assets]
    rows = [max(1, *(len(lines) for lines in captions[start:start + columns]))
            for start in range(0, len(assets), columns)]
    row_heights = [panel_height + 49 + 17 * count for count in rows]
    height = sum(row_heights) + margin * 2
    root = canvas(width, height, width_mm, width_mm * height / width, theme=theme)
    for index, asset in enumerate(assets):
        row, col = divmod(index, columns)
        x, y = margin + col * cell, margin + sum(row_heights[:row])
        label = chr(ord("A") + index) if index < 26 else str(index + 1)
        part(root, "rect", x=x, y=y + 21, width=cell - 6, height=panel_height + 10,
             rx=8, fill=theme.surface, stroke=theme.secondary, stroke_width=1)
        svg_lines(root, [label], x + 7, y, 18, family, bold=True, color=theme.accent)
        artwork_on_svg(root, asset, f"panel{index}-", x + 7, y + 28, cell - 18, panel_height)
        svg_lines(root, captions[index], x + 7, y + panel_height + 33, 12, family)
    svg_save(root, path)


def poster(path, title, authors, sections, art, family, width_mm, height_mm, *,
           font_scale=1, layout="auto", theme=None):
    theme = theme or THEMES["classic"]
    layout = resolve_poster_layout(layout, title)
    width, height, margin = 1000, round(height_mm / width_mm * 1000), 48
    root = canvas(width, height, width_mm, height_mm, theme=theme)
    root.set("data-layout", layout)
    part(root, "title").text = title
    content_width = width - 2 * margin
    title_size, heading_size, body_size = (size * font_scale for size in (38, 22, 16))
    title_lines = wrapped(title, content_width - 28, title_size, family, True)
    title_height = len(title_lines) * title_size * 1.35
    author_lines = wrapped(authors, content_width - 28, body_size * 0.92, family) if authors else []
    author_height = len(author_lines) * body_size * 0.92 * 1.35
    header_height = margin + title_height + author_height + 48
    if theme.name == "modern":
        part(root, "rect", x=0, y=0, width=width, height=header_height, fill=theme.primary)
        title_color, author_color = "#FFFFFF", "#E4F0F2"
    else:
        part(root, "rect", x=margin, y=margin - 9, width=9, height=header_height - margin + 10,
             rx=4, fill=theme.accent)
        title_color, author_color = theme.primary, theme.muted
    y = margin
    y += svg_lines(root, title_lines, margin + (18 if theme.name != "modern" else 0), y,
                   title_size, family, bold=True, color=title_color) + 7
    if author_lines:
        y += svg_lines(root, author_lines, margin + (18 if theme.name != "modern" else 0), y,
                       body_size * 0.92, family, color=author_color) + 7
    part(root, "line", x1=margin, x2=width - margin, y1=y, y2=y,
         stroke=theme.accent if theme.name == "modern" else theme.primary, stroke_width=3)
    content_top = y + 24

    def section_card(x, top, card_width, heading, paragraphs, index, *, compact=False):
        pad = 15 if compact else 19
        hsize = heading_size * (0.94 if compact else 1)
        psize = body_size * (0.91 if compact else 1)
        head_lines = wrapped(heading, card_width - 2 * pad, hsize, family, True)
        body = [line for paragraph in paragraphs
                for line in wrapped(paragraph, card_width - 2 * pad, psize, family)]
        card_height = pad * 2 + len(head_lines) * hsize * 1.35 + 8 + len(body) * psize * 1.35
        part(root, "rect", x=x, y=top, width=card_width, height=card_height, rx=10,
             fill=theme.surface, stroke=theme.secondary, stroke_width=1)
        part(root, "rect", x=x, y=top, width=card_width, height=8, rx=4, fill=theme.palette[index % len(theme.palette)])
        text_y = top + pad
        text_y += svg_lines(root, head_lines, x + pad, text_y, hsize, family, bold=True, color=theme.primary) + 5
        if body:
            svg_lines(root, body, x + pad, text_y, psize, family, color=theme.ink)
        return card_height

    if layout == "graphical_abstract":
        count = max(1, len(sections))
        columns = min(4, count)
        gap = 20
        card_width = (content_width - (columns - 1) * gap) / columns
        groups = [sections[index::columns] for index in range(columns)]
        row_cards = []
        for col, group in enumerate(groups):
            x = margin + col * (card_width + gap)
            col_y = content_top
            for row, (heading, paragraphs) in enumerate(group):
                card_height = section_card(x, col_y, card_width, heading, paragraphs, col + row, compact=True)
                col_y += card_height + 15
            row_cards.append(col_y - content_top)
            if col < columns - 1:
                svg_lines(root, ["→"], x + card_width + 2, content_top + 25, 18, family,
                          bold=True, color=theme.accent, anchor="middle")
        y = content_top + max(row_cards, default=0)
    elif layout == "three_column":
        gap = 18
        card_width = (content_width - 2 * gap) / 3
        groups = [sections[index::3] for index in range(3)]
        bottoms = []
        for col, group in enumerate(groups):
            x = margin + col * (card_width + gap)
            col_y = content_top
            for index, (heading, paragraphs) in enumerate(group):
                card_height = section_card(x, col_y, card_width, heading, paragraphs, col + index)
                col_y += card_height + 16
            bottoms.append(col_y)
        y = max(bottoms, default=content_top)
    else:  # narrative story layout
        gap = 22
        card_width = (content_width - gap) / 2
        bottoms = [content_top, content_top]
        for index, (heading, paragraphs) in enumerate(sections):
            col = index % 2
            x = margin + col * (card_width + gap)
            top = bottoms[col]
            card_height = section_card(x, top, card_width, heading, paragraphs, index)
            bottoms[col] += card_height + 18
            if index < len(sections) - 1:
                center_x = margin + card_width + gap / 2
                part(root, "circle", cx=center_x, cy=top + card_height + 9, r=5, fill=theme.accent)
        y = max(bottoms)

    if art:
        band_gap = 16
        art_top = y + 12
        columns = 1 if layout == "story" and height > width else min(3, len(art))
        rows = ceil(len(art) / columns)
        art_width = (content_width - band_gap * (columns - 1)) / columns
        credit_lines = [wrapped(asset.credit, art_width - 6, body_size * 0.79, family) for asset in art]
        natural_heights = [artwork_height(asset, art_width) for asset in art]
        row_heights = [max(natural_heights[index] for index in range(row * columns,
                                                                    min((row + 1) * columns, len(art))))
                       for row in range(rows)]
        credit_font_size = body_size * 0.79
        row_credit_heights = [max((len(credit_lines[index]) * credit_font_size * 1.35
                                   for index in range(row * columns,
                                                      min((row + 1) * columns, len(art)))), default=0)
                              for row in range(rows)]
        row_gap = 18
        available = height - margin - art_top
        available_images = available - sum(row_credit_heights) - row_gap * rows
        natural_image_height = sum(row_heights)
        scale = min(1, available_images / natural_image_height) if natural_image_height else 0
        if available < 45 * rows or scale < 0.22:
            raise ValueError("Poster figures do not fit. Reduce text or figures, or use a larger page.")
        art_y = art_top
        for row in range(rows):
            row_first = row * columns
            row_last = min(row_first + columns, len(art))
            rendered_row_height = row_heights[row] * scale
            for index in range(row_first, row_last):
                column = index - row_first
                asset = art[index]
                asset_width = art_width * scale
                asset_height = natural_heights[index] * scale
                x = margin + column * (art_width + band_gap) + (art_width - asset_width) / 2
                image_y = art_y + (rendered_row_height - asset_height) / 2
                artwork_on_svg(root, asset, f"poster{index}-", x, image_y,
                               asset_width, asset_height)
                svg_lines(root, credit_lines[index], margin + column * (art_width + band_gap) + 3,
                          art_y + rendered_row_height + 5, credit_font_size,
                          family, color=theme.muted)
            art_y += rendered_row_height + row_credit_heights[row] + row_gap
        y = art_y
    if y > height - margin:
        raise ValueError("Poster copy does not fit. Shorten the sections or adjust the aspect ratio.")
    svg_save(root, path)


def presentation(path, title, authors, slides, *, template, family, zh, theme=None):
    from PIL import Image
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.exc import PackageNotFoundError
    from pptx.oxml.xmlchemy import OxmlElement
    from pptx.enum.shapes import MSO_SHAPE, PP_PLACEHOLDER
    from pptx.util import Pt

    theme = theme or THEMES["classic"]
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

    def style(paragraph, size, *, bold=False, muted=False, color=None):
        paragraph.font.size = Pt(size)
        paragraph.font.bold = bold
        if font:
            paragraph.font.name = font
            props = paragraph._p.get_or_add_pPr().get_or_add_defRPr()
            east_asian = OxmlElement("a:ea")
            east_asian.set("typeface", font)
            props.append(east_asian)
        if not template:
            font_color = color or (theme.muted if muted else theme.primary if bold else theme.ink)
            paragraph.font.color.rgb = RGBColor.from_string(font_color[1:])

    def textbox(slide, text, x, y, w, size, *, bold=False, muted=False, color=None):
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
            style(p, size, bold=bold, muted=muted, color=color)
        return y + line_height * len(lines) + 2

    def start(heading, continued=False):
        slide = deck.slides.add_slide(blank)
        if continued:
            heading += "（续）" if zh else " (continued)"
        text_bottom = textbox(slide, heading, margin, height * 0.085, wide, 32 * base, bold=True)
        if text_bottom > height * 0.36:
            raise ValueError("Slide title does not fit. Shorten the heading.")
        if not template:
            line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(0), Pt(0), Pt(width), Pt(5 * base))
            line.fill.solid()
            line.fill.fore_color.rgb = RGBColor.from_string(theme.accent[1:])
            line.line.fill.background()
            marker = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(margin), Pt(text_bottom + 10 * base), Pt(84 * base), Pt(2 * base))
            marker.fill.solid()
            marker.fill.fore_color.rgb = RGBColor.from_string(theme.primary[1:])
            marker.line.fill.background()
        return slide, text_bottom + 35 * base

    cover = deck.slides.add_slide(blank)
    if not template:
        band = cover.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(0), Pt(0), Pt(width), Pt(height * 0.16))
        band.fill.solid()
        band.fill.fore_color.rgb = RGBColor.from_string(theme.primary[1:])
        band.line.fill.background()
        accent = cover.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(margin), Pt(height * 0.16), Pt(width * 0.20), Pt(5 * base))
        accent.fill.solid()
        accent.fill.fore_color.rgb = RGBColor.from_string(theme.accent[1:])
        accent.line.fill.background()
    y = textbox(cover, title, margin, height * 0.29, wide, 42 * base, bold=True)
    if textbox(cover, authors, margin, y + 23 * base, wide, 20 * base, muted=True) > height * 0.93:
        raise ValueError("Cover title and attribution do not fit.")
    limit = height * 0.91
    for entry in slides:
        heading, notes = entry["title"], entry.get("notes", "")
        layout = resolve_slide_layout(entry.get("layout", "auto"), entry)
        if layout == "section":
            slide = deck.slides.add_slide(blank)
            if not template:
                bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Pt(width), Pt(height))
                bg.fill.solid()
                bg.fill.fore_color.rgb = RGBColor.from_string(theme.primary[1:])
                bg.line.fill.background()
                accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(margin), Pt(height * 0.24), Pt(96 * base), Pt(5 * base))
                accent.fill.solid()
                accent.fill.fore_color.rgb = RGBColor.from_string(theme.accent[1:])
                accent.line.fill.background()
            slide.notes_slide.notes_text_frame.text = notes
            textbox(slide, entry.get("number", ""), margin, height * 0.29, wide, 20 * base,
                    bold=True, muted=True, color="#E4F0F2")
            textbox(slide, heading, margin, height * 0.39, wide, 42 * base, bold=True, color="#FFFFFF")
            if entry.get("subtitle"):
                textbox(slide, entry["subtitle"], margin, height * 0.56, wide, 20 * base,
                        muted=True, color="#E4F0F2")
            continue
        slide, y = start(heading)

        def new_page():
            nonlocal slide, y
            slide, y = start(heading, continued=True)
            slide.notes_slide.notes_text_frame.text = notes

        slide.notes_slide.notes_text_frame.text = notes
        size = 21 * base
        if layout == "agenda":
            items = entry.get("items", entry.get("bullets", []))
            if not 2 <= len(items) <= 8:
                raise ValueError("Agenda slides need two to eight items.")
            row_gap = 9 * base
            row_height = min(61 * base, (limit - y - row_gap * (len(items) - 1)) / len(items))
            for index, item in enumerate(items):
                label = item if isinstance(item, str) else item.get("title", "")
                detail = "" if isinstance(item, str) else item.get("detail", "")
                top = y + index * (row_height + row_gap)
                marker = slide.shapes.add_shape(MSO_SHAPE.OVAL, Pt(margin), Pt(top + 4 * base),
                                                Pt(30 * base), Pt(30 * base))
                marker.fill.solid()
                marker.fill.fore_color.rgb = RGBColor.from_string(theme.palette[index % len(theme.palette)][1:])
                marker.line.fill.background()
                textbox(slide, f"{index + 1:02d}", margin + 6 * base, top + 10 * base,
                        22 * base, 13 * base, bold=True, color="#FFFFFF")
                text_y = textbox(slide, label, margin + 46 * base, top, wide - 46 * base,
                                 19 * base, bold=True)
                if detail:
                    textbox(slide, detail, margin + 46 * base, text_y + 3 * base,
                            wide - 46 * base, 13 * base, muted=True)
            continue
        if layout == "three_column":
            cards = entry.get("columns", entry.get("cards", []))
            if len(cards) != 3:
                raise ValueError("Three-column slides need exactly three column objects.")
            gap = 14 * base
            card_width = (wide - 2 * gap) / 3
            card_height = limit - y
            for index, content in enumerate(cards):
                if not isinstance(content, dict):
                    raise ValueError("Each three-column item must be an object.")
                x = margin + index * (card_width + gap)
                box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(x), Pt(y),
                                             Pt(card_width), Pt(card_height))
                box.fill.solid()
                box.fill.fore_color.rgb = RGBColor.from_string(theme.surface[1:])
                box.line.color.rgb = RGBColor.from_string(theme.palette[index % len(theme.palette)][1:])
                inner_x, inner_width = x + 13 * base, card_width - 26 * base
                card_y = textbox(slide, content.get("heading", content.get("title", "")),
                                 inner_x, y + 16 * base, inner_width, 19 * base, bold=True) + 10 * base
                body = content.get("body", content.get("detail"))
                if body:
                    card_y = textbox(slide, body, inner_x, card_y, inner_width, 15 * base) + 9 * base
                for bullet in content.get("bullets", []):
                    card_y = textbox(slide, "• " + bullet, inner_x, card_y, inner_width,
                                     14 * base) + 8 * base
                if card_y > y + card_height - 8 * base:
                    raise ValueError("Three-column content does not fit. Shorten the text.")
            continue
        if layout == "timeline":
            events = entry.get("events", [])
            if not 2 <= len(events) <= 8:
                raise ValueError("Timeline slides need two to eight events.")
            columns = min(4, len(events))
            rows = ceil(len(events) / columns)
            gap_x, gap_y = 14 * base, 22 * base
            card_width = (wide - gap_x * (columns - 1)) / columns
            card_height = min(132 * base, (limit - y - gap_y * (rows - 1)) / rows)
            for index, event in enumerate(events):
                if not isinstance(event, dict):
                    raise ValueError("Each timeline event must be an object with date or title.")
                row, col = divmod(index, columns)
                x = margin + col * (card_width + gap_x)
                top = y + row * (card_height + gap_y)
                if top + card_height > limit:
                    raise ValueError("Timeline content does not fit. Reduce text or split the slide.")
                box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(x), Pt(top),
                                             Pt(card_width), Pt(card_height))
                box.fill.solid()
                box.fill.fore_color.rgb = RGBColor.from_string(theme.surface[1:])
                box.line.color.rgb = RGBColor.from_string(theme.palette[index % len(theme.palette)][1:])
                inner_x, inner_width = x + 12 * base, card_width - 24 * base
                date = event.get("date", event.get("time", ""))
                event_y = textbox(slide, date, inner_x, top + 12 * base, inner_width,
                                  13 * base, bold=True, color=theme.accent)
                event_y = textbox(slide, event.get("title", ""), inner_x, event_y + 5 * base,
                                  inner_width, 17 * base, bold=True)
                if event.get("detail"):
                    textbox(slide, event["detail"], inner_x, event_y + 5 * base,
                            inner_width, 12 * base, muted=True)
            continue
        if layout == "metric":
            metrics = entry.get("metrics", [])
            if not 1 <= len(metrics) <= 4:
                raise ValueError("Metric slides need one to four metric objects.")
            columns, rows = (1, 1) if len(metrics) == 1 else (2, ceil(len(metrics) / 2))
            gap_x, gap_y = 18 * base, 14 * base
            card_width = (wide - gap_x * (columns - 1)) / columns
            card_height = (limit - y - gap_y * (rows - 1)) / rows
            for index, metric in enumerate(metrics):
                if not isinstance(metric, dict) or "value" not in metric:
                    raise ValueError("Each metric needs a value and may include label, unit and context.")
                row, col = divmod(index, columns)
                x, top = margin + col * (card_width + gap_x), y + row * (card_height + gap_y)
                box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(x), Pt(top),
                                             Pt(card_width), Pt(card_height))
                box.fill.solid()
                box.fill.fore_color.rgb = RGBColor.from_string(theme.surface[1:])
                box.line.color.rgb = RGBColor.from_string(theme.secondary[1:])
                inner_x, inner_width = x + 16 * base, card_width - 32 * base
                metric_y = textbox(slide, metric.get("label", ""), inner_x, top + 11 * base,
                                   inner_width, 13 * base, muted=True)
                value = f"{metric['value']} {metric.get('unit', '')}".strip()
                metric_y = textbox(slide, value, inner_x, metric_y + 5 * base, inner_width,
                                   min(34 * base, card_height * 0.30), bold=True, color=theme.primary)
                if metric.get("context"):
                    textbox(slide, metric["context"], inner_x, metric_y + 4 * base,
                            inner_width, 12 * base, muted=True)
            continue
        if layout == "takeaway":
            statement = entry.get("key_result") or entry.get("takeaway")
            if not statement:
                raise ValueError("Takeaway slides need key_result or takeaway text.")
            box_height = min(104 * base, (limit - y) * 0.48)
            box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(margin), Pt(y),
                                         Pt(wide), Pt(box_height))
            box.fill.solid()
            box.fill.fore_color.rgb = RGBColor.from_string(theme.primary[1:])
            box.line.fill.background()
            textbox(slide, statement, margin + 22 * base, y + 18 * base,
                    wide - 44 * base, 25 * base, bold=True, color="#FFFFFF")
            y += box_height + 18 * base
            for bullet in entry.get("bullets", []):
                y = textbox(slide, "• " + bullet, margin + 8 * base, y, wide - 16 * base,
                            17 * base) + 9 * base
                if y > limit:
                    raise ValueError("Takeaway support points do not fit. Shorten or remove bullets.")
            continue
        if layout == "result" and entry.get("key_result"):
            result_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(margin), Pt(y), Pt(wide), Pt(74 * base))
            result_box.fill.solid()
            result_box.fill.fore_color.rgb = RGBColor.from_string(theme.surface[1:])
            result_box.line.color.rgb = RGBColor.from_string(theme.secondary[1:])
            y = textbox(slide, entry["key_result"], margin + 16 * base, y + 14 * base,
                        wide - 32 * base, 27 * base, bold=True)
            y += 14 * base
        if layout == "comparison":
            left, right = entry.get("left"), entry.get("right")
            if not isinstance(left, dict) or not isinstance(right, dict):
                raise ValueError("Comparison slides need left and right objects with heading and bullets.")
            gap = 18 * base
            column_width = (wide - gap) / 2
            for index, content in enumerate((left, right)):
                x = margin + index * (column_width + gap)
                box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(x), Pt(y), Pt(column_width), Pt(limit - y))
                box.fill.solid()
                box.fill.fore_color.rgb = RGBColor.from_string(theme.surface[1:])
                box.line.color.rgb = RGBColor.from_string(theme.secondary[1:])
                column_y = y + 16 * base
                column_y = textbox(slide, content.get("heading", ""), x + 14 * base, column_y,
                                   column_width - 28 * base, 23 * base, bold=True) + 10 * base
                for bullet in content.get("bullets", []):
                    column_y = textbox(slide, "• " + bullet, x + 14 * base, column_y,
                                       column_width - 28 * base, 17 * base) + 8 * base
                if column_y > limit - 10 * base:
                    raise ValueError("Comparison content does not fit. Shorten the text.")
            continue
        if layout == "process":
            steps = entry.get("steps", [])
            if not steps:
                raise ValueError("Process slides need a non-empty steps list.")
            columns = min(5, len(steps))
            gap = 12 * base
            box_width = (wide - gap * (columns - 1)) / columns
            box_height = min(150 * base, max(86 * base, (limit - y) * 0.62))
            for index, step in enumerate(steps):
                if not isinstance(step, (str, dict)):
                    raise ValueError("Each process step must be text or an object with title and detail.")
                label = step if isinstance(step, str) else step.get("title", "")
                detail = "" if isinstance(step, str) else step.get("detail", "")
                row, col = divmod(index, columns)
                x = margin + col * (box_width + gap)
                top = y + row * (box_height + 22 * base)
                if top + box_height > limit:
                    raise ValueError("Process steps do not fit. Reduce steps or split the slide.")
                box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(x), Pt(top), Pt(box_width), Pt(box_height))
                box.fill.solid()
                box.fill.fore_color.rgb = RGBColor.from_string(theme.surface[1:])
                box.line.color.rgb = RGBColor.from_string(theme.palette[index % len(theme.palette)][1:])
                textbox(slide, f"{index + 1:02d}", x + 10 * base, top + 10 * base, box_width - 20 * base,
                        14 * base, bold=True, muted=True)
                text_y = textbox(slide, label, x + 10 * base, top + 34 * base, box_width - 20 * base,
                                 18 * base, bold=True)
                if detail:
                    textbox(slide, detail, x + 10 * base, text_y + 5 * base, box_width - 20 * base,
                            13 * base, muted=True)
                if col < columns - 1 and index < len(steps) - 1:
                    arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Pt(x + box_width - 5 * base),
                                                   Pt(top + box_height / 2 - 7 * base), Pt(16 * base), Pt(14 * base))
                    arrow.fill.solid()
                    arrow.fill.fore_color.rgb = RGBColor.from_string(theme.accent[1:])
                    arrow.line.fill.background()
            continue
        if layout == "figure_text":
            assets = entry.get("art", [])
            if not assets:
                raise ValueError("Figure and text slides need at least one figure.")
            if len(assets) > 4:
                raise ValueError("Figure and text slides support at most four figures.")
            panel_height = limit - y
            if panel_height < height * 0.36:
                raise ValueError("Figure and text panels do not fit below the slide title.")
            gap = 18 * base
            figure_width = wide * 0.59
            text_x = margin + figure_width + gap
            text_width = wide - figure_width - gap

            panel = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(margin), Pt(y),
                                           Pt(figure_width), Pt(panel_height))
            panel.fill.solid()
            panel.fill.fore_color.rgb = RGBColor.from_string(theme.surface[1:])
            panel.line.color.rgb = RGBColor.from_string(theme.secondary[1:])
            panel_pad = 13 * base
            columns = min(2, len(assets))
            rows = ceil(len(assets) / columns)
            cell_gap = 8 * base
            cell_width = (figure_width - panel_pad * 2 - cell_gap * (columns - 1)) / columns
            cell_height = (panel_height - panel_pad * 2 - cell_gap * (rows - 1)) / rows
            for index, asset in enumerate(assets):
                if not asset.png:
                    raise ValueError("Figure and text slides need PNG previews for each figure.")
                row, column = divmod(index, columns)
                cell_x = margin + panel_pad + column * (cell_width + cell_gap)
                cell_y = y + panel_pad + row * (cell_height + cell_gap)
                with Image.open(asset.png) as image:
                    scale = min(cell_width / image.width, cell_height / image.height)
                    image_width, image_height = image.width * scale, image.height * scale
                slide.shapes.add_picture(str(asset.png),
                                         Pt(cell_x + (cell_width - image_width) / 2),
                                         Pt(cell_y + (cell_height - image_height) / 2),
                                         width=Pt(image_width), height=Pt(image_height))

            text_panel = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(text_x), Pt(y),
                                                Pt(text_width), Pt(panel_height))
            text_panel.fill.solid()
            text_panel.fill.fore_color.rgb = RGBColor.from_string(theme.surface[1:])
            text_panel.line.color.rgb = RGBColor.from_string(theme.secondary[1:])
            inner_x = text_x + 16 * base
            inner_width = text_width - 32 * base
            text_y = y + 18 * base
            label = "核心结论" if zh else "Key finding"
            text_y = textbox(slide, label, inner_x, text_y, inner_width, 14 * base,
                             bold=True, color=theme.accent) + 10 * base
            if entry.get("key_result"):
                text_y = textbox(slide, entry["key_result"], inner_x, text_y,
                                 inner_width, 20 * base, bold=True) + 12 * base
            for bullet in entry.get("bullets", []):
                text_y = textbox(slide, "• " + bullet, inner_x, text_y,
                                 inner_width, 16 * base) + 10 * base
            for asset in assets:
                if asset.credit:
                    credit = wrapped(asset.credit, inner_width, 10 * base, family)
                    text_y = textbox(slide, "\n".join(credit), inner_x, text_y,
                                     inner_width, 10 * base, muted=True) + 6 * base
            if text_y > y + panel_height - 8 * base:
                raise ValueError("Figure and text content does not fit. Shorten the key result or bullets.")
            continue
        if layout == "summary" and entry.get("bullets"):
            for bullet in entry["bullets"]:
                y = textbox(slide, "✓  " + bullet, margin, y, wide, size, bold=True) + 12 * base
            continue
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
