"""Check a produced artifact against the machine-checkable rules of a standard.

Only what a program can decide is decided here. Everything else is returned as
a manual check, because a passing rule set is not a scientific review.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from .errors import ValidationError
from .figure_style import is_text_font, text_font_candidates
from .models import Artifact
from .registry import Registry
from .standards import MANUAL_CHECKS, StandardRecord

SVG_NS = "{http://www.w3.org/2000/svg}"
LENGTH_UNITS = {"mm": 1.0, "cm": 10.0, "in": 25.4, "pt": 25.4 / 72, "px": 25.4 / 96}
WIDTH_TOLERANCE_MM = 0.5


def _length(value: str | None) -> float | None:
    if not value:
        return None
    match = re.fullmatch(r"(\d+(?:\.\d*)?)\s*(mm|cm|in|pt|px)?", value.strip())
    if not match:
        return None
    return float(match.group(1)) * LENGTH_UNITS[match.group(2) or "px"]


def _user_unit_pt(root: ET.Element) -> float:
    """Points per SVG user unit, derived from the page size and the viewBox.

    Matplotlib writes the page size in points and a viewBox in the same units,
    so a font size given in user units is already a point size. Assuming a
    96 dpi pixel would understate every size by a factor of 0.75.
    """
    width_mm = _length(root.get("width"))
    parts = (root.get("viewBox") or "").split()
    if width_mm is None or len(parts) != 4:
        return 1.0
    try:
        viewbox_width = float(parts[2])
    except ValueError:
        return 1.0
    if viewbox_width <= 0:
        return 1.0
    return (width_mm * 72 / 25.4) / viewbox_width


def _font_size_pt(value: str, unit_pt: float) -> float | None:
    match = re.fullmatch(r"([\d.]+)\s*(pt|mm|cm|in|px)?", value.strip())
    if not match:
        return None
    number, unit = float(match.group(1)), match.group(2)
    if unit == "pt":
        return number
    if unit in ("mm", "cm", "in"):
        length = _length(value)
        return None if length is None else length * 72 / 25.4
    return number * unit_pt


def _finding(rule: str, status: str, detail: str, level: str | None) -> dict[str, Any]:
    return {"rule": rule, "status": status, "detail": detail, "requirement_level": level}


def _svg_root(path: Path) -> ET.Element | None:
    try:
        return ET.parse(path).getroot()
    except (OSError, ET.ParseError):
        return None


def check_artifact(registry: Registry, artifact_id: str, standard: StandardRecord) -> dict[str, Any]:
    """Compare an artifact's files with the standard's checkable figure limits."""
    artifact = registry.get(artifact_id)
    if not isinstance(artifact, Artifact):
        from .errors import ValidationError

        raise ValidationError(f"{artifact_id} is a {artifact.kind}, not an artifact")
    figure = standard.figure
    level = figure.requirement_level if figure else None
    findings: list[dict[str, Any]] = []
    if figure is None:
        return {
            "artifact": artifact_id, "standard": standard.id,
            "findings": [_finding("figure_rules", "not_checkable",
                                  "the standard records no machine-checkable figure limits", level)],
            "manual_checks": list(MANUAL_CHECKS),
            "scope": "machine-checkable structure only; not a scientific or editorial review",
        }

    paths = {Path(item.path).suffix.lower().lstrip("."): registry.workspace.root / item.path
             for item in registry.registered_files(artifact_id)}
    svg_path = paths.get("svg")
    root = _svg_root(svg_path) if svg_path and svg_path.is_file() else None

    findings.append(_check_width(root, figure, level))
    findings.append(_check_text_size(root, figure, level))
    findings.append(_check_formats(paths, figure, level))
    findings.append(_check_fonts(root, figure, level))
    findings.append(_check_resolution(root, paths, figure, level))

    return {
        "artifact": artifact_id,
        "standard": standard.id,
        "anchor": standard.anchor(),
        "findings": findings,
        "manual_checks": list(MANUAL_CHECKS),
        "scope": "machine-checkable structure only; not a scientific or editorial review",
    }


def _check_width(root: ET.Element | None, figure, level) -> dict[str, Any]:
    if root is None:
        return _finding("figure_width", "not_checkable", "no readable SVG page size", level)
    width = _length(root.get("width"))
    if width is None:
        return _finding("figure_width", "not_checkable", "the SVG declares no page width", level)
    if figure.maximum_width_mm is not None:
        if width <= figure.maximum_width_mm + WIDTH_TOLERANCE_MM:
            return _finding("figure_width", "pass",
                            f"page width {width:.1f} mm is within the stated maximum "
                            f"{figure.maximum_width_mm} mm", level)
        return _finding("figure_width", "finding",
                        f"page width {width:.1f} mm exceeds the stated maximum "
                        f"{figure.maximum_width_mm} mm", level)
    allowed = [value for value in (figure.single_column_width_mm, figure.double_column_width_mm)
               if value is not None]
    if not allowed:
        return _finding("figure_width", "not_checkable", "the standard states no typical widths", level)
    if any(abs(width - value) <= WIDTH_TOLERANCE_MM for value in allowed):
        return _finding("figure_width", "pass",
                        f"page width {width:.1f} mm matches a stated typical width", level)
    return _finding("figure_width", "finding",
                    f"page width {width:.1f} mm matches none of {allowed} mm", level)


def _check_text_size(root: ET.Element | None, figure, level) -> dict[str, Any]:
    if figure.text_size_pt is None:
        return _finding("text_size", "not_checkable", "the standard states no text size range", level)
    if root is None:
        return _finding("text_size", "not_checkable", "no readable SVG", level)
    unit_pt = _user_unit_pt(root)
    sizes = set()
    for node in root.iter():
        value = node.get("font-size")
        if value:
            parsed = _font_size_pt(value, unit_pt)
            if parsed is not None:
                sizes.add(round(parsed, 2))
        style = node.get("style") or ""
        match = re.search(r"font-size:\s*([^;]+)", style)
        if match:
            parsed = _font_size_pt(match.group(1), unit_pt)
            if parsed is not None:
                sizes.add(round(parsed, 2))
    if not sizes:
        return _finding("text_size", "not_checkable", "the SVG declares no font sizes", level)
    low, high = figure.text_size_pt
    outside = sorted(size for size in sizes if not low - 0.01 <= size <= high + 0.01)
    if outside:
        return _finding("text_size", "finding",
                        f"font sizes outside {low}–{high} pt: {outside}", level)
    return _finding("text_size", "pass", f"all declared font sizes fall within {low}–{high} pt", level)


def _check_formats(paths: dict[str, Path], figure, level) -> dict[str, Any]:
    if not figure.preferred_vector_formats:
        return _finding("vector_format", "not_checkable", "the standard states no preferred formats", level)
    preferred = {value.lower() for value in figure.preferred_vector_formats}
    produced = {suffix for suffix, path in paths.items() if path.is_file()}
    if produced & preferred:
        return _finding("vector_format", "pass",
                        f"produced {sorted(produced & preferred)}", level)
    return _finding("vector_format", "finding",
                    f"produced {sorted(produced)}; preferred vector formats are {sorted(preferred)}", level)


def _check_fonts(root: ET.Element | None, figure, level) -> dict[str, Any]:
    if not figure.vector_font_families:
        return _finding("font_family", "not_checkable", "the standard states no font families", level)
    if root is None:
        return _finding("font_family", "not_checkable", "no readable SVG", level)
    allowed = {candidate.lower()
               for family in figure.vector_font_families if is_text_font(family)
               for candidate in text_font_candidates(family)}
    # A font-family list is "primary, then fallbacks"; only the primary entry
    # decides which face is actually used.
    primary: set[str] = set()
    for node in root.iter():
        value = node.get("font-family")
        if value:
            primary.add(value.split(",")[0].strip().strip("'\"").lower())
        style = node.get("style") or ""
        match = re.search(r"font-family:\s*([^;]+)", style)
        if match:
            primary.add(match.group(1).split(",")[0].strip().strip("'\"").lower())
    primary.discard("")
    if not primary:
        return _finding("font_family", "not_checkable", "the SVG declares no font families", level)
    outside = sorted(name for name in primary if name not in allowed)
    if outside:
        return _finding("font_family", "finding",
                        f"primary font families outside the stated set: {outside}", level)
    return _finding("font_family", "pass",
                    f"primary font families {sorted(primary)} are within the stated set", level)


def _check_resolution(root: ET.Element | None, paths: dict[str, Path], figure, level) -> dict[str, Any]:
    if figure.raster_resolution_dpi is None:
        return _finding("raster_resolution", "not_checkable",
                        "the standard states no resolution figure", level)
    png = paths.get("png")
    if root is None or png is None or not png.is_file():
        return _finding("raster_resolution", "not_checkable",
                        "needs both an SVG page size and a raster file", level)
    width = _length(root.get("width"))
    if not width:
        return _finding("raster_resolution", "not_checkable", "the SVG declares no page width", level)
    try:
        from PIL import Image

        with Image.open(png) as image:
            pixels = image.size[0]
    except (OSError, ImportError):
        return _finding("raster_resolution", "not_checkable", "the raster file could not be read", level)
    dpi = pixels * 25.4 / width
    if dpi + 0.5 < figure.raster_resolution_dpi:
        return _finding("raster_resolution", "finding",
                        f"effective {dpi:.0f} dpi is below the stated {figure.raster_resolution_dpi:.0f} dpi",
                        level)
    return _finding("raster_resolution", "pass",
                    f"effective {dpi:.0f} dpi meets the stated {figure.raster_resolution_dpi:.0f} dpi", level)


IDENTIFIER = re.compile(r"\[([A-Z]{1,2})(?:/([A-Z]{1,2}))?\]")


def check_reference_list(text: str, standard: StandardRecord, label: str = "references") -> dict[str, Any]:
    """Check identifier codes in a reference list against the standard's tables.

    Only the identifier codes are decided here. Whether an entry is the right
    type, whether the fields are complete and whether the punctuation follows
    the standard stay manual checks.
    """
    allowed_types = {code.upper() for code in standard.reference_type_codes.values()}
    allowed_carriers = {code.upper() for code in standard.carrier_type_codes.values()}
    findings: list[dict[str, Any]] = []
    if not allowed_types:
        return {
            "source": label, "standard": standard.id,
            "findings": [_finding("reference_identifiers", "not_checkable",
                                  "the standard records no identifier code tables", None)],
            "manual_checks": list(MANUAL_CHECKS),
            "scope": "identifier codes only; not a check of the entries themselves",
        }

    entries = [line.strip() for line in text.splitlines() if line.strip()]
    for number, entry in enumerate(entries, start=1):
        matches = IDENTIFIER.findall(entry)
        if not matches:
            findings.append({
                "rule": "type_identifier", "status": "finding", "entry": number,
                "detail": "条目未出现文献类型标识；本标准对多数类型要求必备，"
                          "标准化文件的类型标识为可选，需人工判断",
                "requirement_level": "required",
            })
            continue
        for type_code, carrier_code in matches:
            if type_code not in allowed_types:
                findings.append({
                    "rule": "type_identifier", "status": "finding", "entry": number,
                    "detail": f"文献类型标识 {type_code} 不在本标准表 A.1 中",
                    "requirement_level": "required",
                })
            if carrier_code and carrier_code not in allowed_carriers:
                findings.append({
                    "rule": "carrier_identifier", "status": "finding", "entry": number,
                    "detail": f"电子资源载体标识 {carrier_code} 不在本标准表 A.2 中",
                    "requirement_level": "required",
                })

    return {
        "source": label,
        "standard": standard.id,
        "anchor": standard.anchor(),
        "entries": len(entries),
        "allowed_type_codes": sorted(allowed_types),
        "allowed_carrier_codes": sorted(allowed_carriers),
        "findings": findings,
        "manual_checks": list(MANUAL_CHECKS),
        "scope": "identifier codes only; entry completeness, field order and punctuation "
                 "are manual checks",
    }


UNIT_HINT = re.compile(r"[（(\[]\s*([^）)\]]+)\s*[）)\]]\s*$")


def _looks_numeric(values: list[str]) -> bool:
    try:
        for value in values:
            float(value.replace(",", "").strip())
    except ValueError:
        return False
    return True


def check_table_file(path: Path, standard: StandardRecord | None = None,
                     label: str | None = None) -> dict[str, Any]:
    """Check the structure of a CSV table and list what stays a manual check.

    Only structure is decided here: rectangularity, a usable header, a unit on
    numeric columns and missing cells. Whether the table is scientifically
    correct, or follows a journal's typographic rules, is not decided.
    """
    import csv

    if path.suffix.lower() != ".csv":
        raise ValidationError("Table checks read UTF-8 CSV files; other formats are manual checks")
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream))
    except (OSError, UnicodeError, csv.Error) as exc:
        raise ValidationError(f"Cannot read the table: {exc}") from None
    if len(rows) < 2:
        raise ValidationError("A table needs a header row and at least one data row")

    header, body = rows[0], rows[1:]
    findings: list[dict[str, Any]] = []
    width = len(header)

    ragged = [index + 2 for index, row in enumerate(body) if len(row) != width]
    if ragged:
        findings.append({"rule": "rectangular", "status": "finding",
                         "detail": f"rows with a different column count: {ragged}",
                         "requirement_level": "required"})

    if any(not cell.strip() for cell in header):
        findings.append({"rule": "header_present", "status": "finding",
                         "detail": "the header has an empty column name",
                         "requirement_level": "required"})
    duplicates = sorted({name for name in header if header.count(name) > 1})
    if duplicates:
        findings.append({"rule": "header_unique", "status": "finding",
                         "detail": f"duplicate column names: {duplicates}",
                         "requirement_level": "required"})

    missing_units = []
    for index, name in enumerate(header):
        column = [row[index] for row in body if index < len(row) and row[index].strip()]
        if not column or not _looks_numeric(column):
            continue
        if not UNIT_HINT.search(name.strip()):
            missing_units.append(name)
    if missing_units:
        findings.append({"rule": "column_unit", "status": "finding",
                         "detail": f"numeric columns declare no unit: {missing_units}",
                         "requirement_level": "guidance"})

    empty = sum(1 for row in body for cell in row if not cell.strip())
    if empty:
        findings.append({"rule": "empty_cells", "status": "finding",
                         "detail": f"{empty} empty cell(s); confirm they are genuinely missing",
                         "requirement_level": "guidance"})

    manual = list(MANUAL_CHECKS)
    if standard is not None:
        for rule in standard.rules:
            if re.search(r"表|table", rule.statement, re.I):
                manual.append(f"[{standard.id}] {rule.statement}")

    return {
        "source": label or str(path),
        "standard": standard.id if standard is not None else None,
        "rows": len(body),
        "columns": width,
        "findings": findings,
        "manual_checks": manual,
        "scope": "table structure only; scientific correctness and typographic rules "
                 "stay manual checks",
    }
