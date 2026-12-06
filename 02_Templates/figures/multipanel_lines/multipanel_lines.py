"""Render a shared-axis small-multiple line figure from a wide CSV."""

import argparse
import csv
import hashlib
import json
import math
import shutil
import tempfile
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


PALETTE_PATH = Path(__file__).resolve().with_name("series_palette_6.json")


def parse_csv(data: bytes):
    text = data.decode("utf-8-sig")
    rows = list(csv.reader(text.splitlines()))
    if not rows:
        raise ValueError("CSV is empty")
    headers = [cell.strip() for cell in rows[0]]
    if len(headers) < 2 or len(headers) > 7:
        raise ValueError("CSV must have one x column and 1 to 6 series columns")
    if any(not name for name in headers) or len(set(headers)) != len(headers):
        raise ValueError("CSV headers must be non-empty and unique")
    values = []
    for line_number, row in enumerate(rows[1:], start=2):
        if len(row) != len(headers):
            raise ValueError(f"Expected {len(headers)} columns at line {line_number}")
        try:
            parsed = [float(value) for value in row]
        except ValueError as error:
            raise ValueError(f"Non-numeric value at line {line_number}") from error
        if not all(math.isfinite(value) for value in parsed):
            raise ValueError(f"Non-finite value at line {line_number}")
        values.append(parsed)
    if len(values) < 2:
        raise ValueError("At least two data rows are required")
    if any(values[i][0] >= values[i + 1][0] for i in range(len(values) - 1)):
        raise ValueError("x values must be strictly increasing")
    return headers, values


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="wide CSV: x column followed by 1-6 series columns")
    parser.add_argument("--out", required=True, type=Path, help="new output directory; must not already exist")
    parser.add_argument("--x-label", help="x-axis meaning and unit; defaults to a warning label")
    parser.add_argument("--y-label", help="shared y-axis meaning and unit; defaults to a warning label")
    parser.add_argument("--titles", help="optional comma-separated panel titles, one per series")
    parser.add_argument("--source-kind", choices=("experiment", "public", "simulation"), required=True)
    parser.add_argument("--source-reference", default="not supplied", help="citation, DOI, file ID, or project record")
    parser.add_argument("--source-note", default="", help="brief provenance or processing note")
    parser.add_argument("--width-mm", type=float, default=150.0)
    parser.add_argument("--panel-height-mm", type=float, default=38.0)
    parser.add_argument("--text-size-pt", type=float, default=8.0)
    parser.add_argument("--font-family", help="Optional installed font family for figure labels")
    parser.add_argument("--palette-file", type=Path, default=PALETTE_PATH,
                        help="Optional JSON series palette; defaults to the bundled palette")
    args = parser.parse_args()

    input_path = args.input.resolve()
    output_path = args.out.resolve()
    if not input_path.is_file():
        parser.error(f"input file not found: {input_path}")
    if output_path.exists():
        parser.error(f"output directory already exists: {output_path}")
    if output_path.parent != Path(output_path.parent.anchor) and not output_path.parent.exists():
        parser.error(f"output parent directory does not exist: {output_path.parent}")
    if not all(math.isfinite(x) and x > 0 for x in (args.width_mm, args.panel_height_mm, args.text_size_pt)):
        parser.error("width, panel height, and text size must be finite positive numbers")

    try:
        input_data = input_path.read_bytes()
        headers, rows = parse_csv(input_data)
        palette_data = args.palette_file.read_bytes()
        palette = json.loads(palette_data)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
        parser.error(str(error))

    series_count = len(headers) - 1
    titles = [value.strip() for value in args.titles.split(",")] if args.titles else headers[1:]
    if len(titles) != series_count or any(not title for title in titles):
        parser.error("--titles must provide one non-empty comma-separated title per series")

    x = [row[0] for row in rows]
    series = [[row[i + 1] for row in rows] for i in range(series_count)]
    colors = palette["colors"]
    height_mm = 22 + series_count * args.panel_height_mm
    matplotlib.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [args.font_family or "Arial", "DejaVu Sans"],
        "font.size": args.text_size_pt,
        "axes.labelsize": args.text_size_pt,
        "axes.titlesize": args.text_size_pt,
        "xtick.labelsize": max(5, args.text_size_pt - 1),
        "ytick.labelsize": max(5, args.text_size_pt - 1),
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        # Keep SVG labels as editable text objects in vector editors.
        "svg.fonttype": "none",
    })

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".multipanel-lines-", dir=output_path.parent) as temp:
        stage = Path(temp)
        fig, axes = plt.subplots(
            series_count,
            1,
            sharex=True,
            sharey=True,
            figsize=(args.width_mm / 25.4, height_mm / 25.4),
            squeeze=False,
        )
        axes = [row[0] for row in axes]
        for index, (ax, title, y) in enumerate(zip(axes, titles, series)):
            item = colors[index]
            ax.plot(x, y, color=item["hex"], linestyle=item["matplotlib_linestyle"], linewidth=1.15)
            ax.set_title(f"{chr(65 + index)}. {title}", loc="left", pad=3)
            ax.tick_params(length=2.5, width=0.6)
        fig.supylabel(args.y_label or "Y value (meaning/unit not supplied)", x=0.035)
        axes[-1].set_xlabel(args.x_label or f"{headers[0]} (meaning/unit not supplied)")
        fig.subplots_adjust(left=0.14, right=0.98, top=0.93, bottom=0.08, hspace=0.42)
        for extension, kwargs in (("svg", {}), ("pdf", {}), ("png", {"dpi": 300})):
            fig.savefig(stage / f"figure.{extension}", **kwargs)
        plt.close(fig)

        (stage / "input.csv").write_bytes(input_data)
        script_data = Path(__file__).read_bytes()
        (stage / "multipanel_lines.py").write_bytes(script_data)
        (stage / "series_palette_6.json").write_bytes(palette_data)
        provenance = {
            "template": "multipanel-lines-v0.1",
            "created": date.today().isoformat(),
            "source_kind": args.source_kind,
            "source_reference": args.source_reference,
            "source_note": args.source_note,
            "input_file": input_path.name,
            "input_sha256": sha256(input_data),
            "script_sha256": sha256(script_data),
            "palette_file": "series_palette_6.json",
            "palette_sha256": sha256(palette_data),
            "x_header": headers[0],
            "x_label": args.x_label or "meaning/unit not supplied; replace before scientific use",
            "y_label": args.y_label or "meaning/unit not supplied; replace before scientific use",
            "series_headers": headers[1:],
            "panel_titles": titles,
            "rows": len(rows),
            "transformation": "none; input values plotted in original row order",
            "shared_axes": {"x": True, "y": True},
            "size_mm": {"width": args.width_mm, "height": height_mm, "panel_height": args.panel_height_mm},
            "text_size_pt": args.text_size_pt,
            "matplotlib_version": matplotlib.__version__,
        }
        (stage / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.rename(output_path)
    print(f"Created {output_path}")
    print(f"Series: {series_count}; rows: {len(rows)}; transformations: none")


if __name__ == "__main__":
    main()
