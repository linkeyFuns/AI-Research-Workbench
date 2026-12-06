"""Plot a complete rectangular grid from explicit CSV cell bounds without interpolation."""

import argparse
import csv
import hashlib
import json
import math
import tempfile
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle


REQUIRED_COLUMNS = {"x_left", "x_right", "y_bottom", "y_top", "value"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_csv(data: bytes):
    reader = csv.DictReader(data.decode("utf-8-sig").splitlines())
    headers = reader.fieldnames
    if not headers or len(headers) != len(set(headers)) or not REQUIRED_COLUMNS.issubset(headers):
        raise ValueError("CSV must have unique headers and contain x_left,x_right,y_bottom,y_top,value")
    cells = []
    for line_number, row in enumerate(reader, start=2):
        if None in row:
            raise ValueError(f"Unexpected extra field at line {line_number}")
        try:
            values = {key: float(row[key]) for key in REQUIRED_COLUMNS}
        except (TypeError, ValueError) as error:
            raise ValueError(f"All cell bounds and values must be numeric at line {line_number}") from error
        if not all(math.isfinite(value) for value in values.values()):
            raise ValueError(f"All cell bounds and values must be finite at line {line_number}")
        if values["x_left"] >= values["x_right"] or values["y_bottom"] >= values["y_top"]:
            raise ValueError(f"Cell bounds must increase at line {line_number}")
        cells.append(values)
    if not cells:
        raise ValueError("CSV must contain at least one cell")

    x_intervals = sorted({(cell["x_left"], cell["x_right"]) for cell in cells})
    y_intervals = sorted({(cell["y_bottom"], cell["y_top"]) for cell in cells})
    for intervals, axis in ((x_intervals, "x"), (y_intervals, "y")):
        for previous, current in zip(intervals, intervals[1:]):
            if current[0] < previous[1]:
                raise ValueError(f"Overlapping {axis} cell intervals are not allowed")
    seen = set()
    for cell in cells:
        key = (cell["x_left"], cell["x_right"], cell["y_bottom"], cell["y_top"])
        if key in seen:
            raise ValueError("Duplicate cell bounds found")
        seen.add(key)
    if len(cells) != len(x_intervals) * len(y_intervals):
        raise ValueError("Cells must form a complete Cartesian grid; missing cells are not inferred")
    return headers, cells, x_intervals, y_intervals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="long-form UTF-8 CSV containing explicit cell bounds and values")
    parser.add_argument("--out", required=True, type=Path, help="new output directory; must not already exist")
    parser.add_argument("--x-label", required=True, help="x-axis meaning and unit")
    parser.add_argument("--y-label", required=True, help="y-axis meaning and unit")
    parser.add_argument("--color-label", required=True, help="colorbar meaning and unit")
    parser.add_argument("--title", default="", help="optional figure title")
    parser.add_argument("--color-min", type=float, required=True, help="explicit lower color limit")
    parser.add_argument("--color-max", type=float, required=True, help="explicit upper color limit")
    parser.add_argument("--cmap", choices=("viridis", "plasma", "cividis", "magma"), default="viridis")
    parser.add_argument("--aspect", choices=("auto", "equal"), default="auto")
    parser.add_argument("--source-kind", choices=("experiment", "public", "simulation"), required=True)
    parser.add_argument("--source-reference", required=True, help="citation, DOI, dataset ID, or project record")
    parser.add_argument("--source-note", default="", help="brief provenance or processing note")
    parser.add_argument("--width-mm", type=float, default=120.0)
    parser.add_argument("--height-mm", type=float, default=92.0)
    parser.add_argument("--text-size-pt", type=float, default=8.0)
    parser.add_argument("--font-family", help="Optional installed font family for figure labels")
    args = parser.parse_args()

    input_path = args.input.resolve()
    output_path = args.out.resolve()
    if not input_path.is_file():
        parser.error(f"input file not found: {input_path}")
    if output_path.exists():
        parser.error(f"output directory already exists: {output_path}")
    if not output_path.parent.exists():
        parser.error(f"output parent directory does not exist: {output_path.parent}")
    if not all(math.isfinite(value) and value > 0 for value in (args.width_mm, args.height_mm, args.text_size_pt)):
        parser.error("width, height, and text size must be finite positive numbers")
    if not math.isfinite(args.color_min) or not math.isfinite(args.color_max) or args.color_min >= args.color_max:
        parser.error("color limits must be finite and color-min must be smaller than color-max")

    try:
        input_data = input_path.read_bytes()
        headers, cells, x_intervals, y_intervals = parse_csv(input_data)
    except (OSError, UnicodeDecodeError, ValueError) as error:
        parser.error(str(error))
    values = [cell["value"] for cell in cells]
    if min(values) < args.color_min or max(values) > args.color_max:
        parser.error("color limits must enclose every input value; clipping is not performed")

    matplotlib.rcParams.update({
        "svg.fonttype": "none",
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
    })
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".cell-map-", dir=output_path.parent) as temp:
        stage = Path(temp)
        fig, ax = plt.subplots(figsize=(args.width_mm / 25.4, args.height_mm / 25.4))
        patches = [Rectangle((c["x_left"], c["y_bottom"]), c["x_right"] - c["x_left"], c["y_top"] - c["y_bottom"]) for c in cells]
        collection = PatchCollection(patches, cmap=args.cmap, norm=Normalize(vmin=args.color_min, vmax=args.color_max),
                                     linewidth=0, edgecolor="none", antialiased=False)
        collection.set_array(values)
        ax.add_collection(collection)
        ax.set_xlim(min(x[0] for x in x_intervals), max(x[1] for x in x_intervals))
        ax.set_ylim(min(y[0] for y in y_intervals), max(y[1] for y in y_intervals))
        ax.set_aspect(args.aspect)
        ax.set_xlabel(args.x_label)
        ax.set_ylabel(args.y_label)
        if args.title:
            ax.set_title(args.title, loc="left")
        colorbar = fig.colorbar(collection, ax=ax, pad=0.03)
        colorbar.set_label(args.color_label)
        ax.tick_params(length=2.5, width=0.6)
        fig.subplots_adjust(left=0.17, right=0.83, top=0.92 if args.title else 0.98, bottom=0.16)
        for extension, options in (("svg", {}), ("pdf", {}), ("png", {"dpi": 300})):
            fig.savefig(stage / f"figure.{extension}", **options)
        plt.close(fig)

        script_data = Path(__file__).read_bytes()
        (stage / "input.csv").write_bytes(input_data)
        (stage / "cell_map.py").write_bytes(script_data)
        provenance = {
            "template": "cell-map-v0.2",
            "svg_text_policy": "svg.fonttype=none; Matplotlib text labels are emitted as editable SVG text elements.",
            "created": date.today().isoformat(),
            "source_kind": args.source_kind,
            "source_reference": args.source_reference,
            "source_note": args.source_note,
            "input_file": input_path.name,
            "input_sha256": sha256(input_data),
            "script_sha256": sha256(script_data),
            "columns": headers,
            "rows_and_cells": len(cells),
            "grid_shape": {"y_intervals": len(y_intervals), "x_intervals": len(x_intervals)},
            "x_label": args.x_label,
            "y_label": args.y_label,
            "color_label": args.color_label,
            "color_limits": {"minimum": args.color_min, "maximum": args.color_max},
            "colormap": args.cmap,
            "aspect": args.aspect,
            "transformation": "none; values and explicit cell bounds plotted without interpolation, aggregation, sorting, or clipping",
            "size_mm": {"width": args.width_mm, "height": args.height_mm},
            "text_size_pt": args.text_size_pt,
            "matplotlib_version": matplotlib.__version__,
        }
        (stage / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.rename(output_path)
    print(f"Created {output_path}")
    print(f"Grid: {len(y_intervals)} × {len(x_intervals)}; cells: {len(cells)}; interpolation: none; clipping: none")


if __name__ == "__main__":
    main()
