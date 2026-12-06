"""Draw grouped/stacked bars or raw-observation box/violin comparisons."""
from __future__ import annotations

import argparse
import csv
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


PALETTE_PATH = Path(__file__).resolve().parent / "multipanel_lines" / "series_palette_6.json"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def finite_number(value, line):
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Expected a numeric value at line {line}") from exc
    if not math.isfinite(number):
        raise ValueError(f"Expected a finite value at line {line}")
    return number


def read_bar(data: bytes):
    rows = list(csv.reader(data.decode("utf-8-sig").splitlines()))
    if not rows:
        raise ValueError("CSV is empty")
    headers = [name.strip() for name in rows[0]]
    if len(headers) < 2 or len(headers) > 7 or any(not name for name in headers) or len(set(headers)) != len(headers):
        raise ValueError("Bar CSV needs category plus one to six uniquely named series columns")
    categories, values = [], []
    for line, row in enumerate(rows[1:], 2):
        if len(row) != len(headers) or not row[0].strip():
            raise ValueError(f"Expected a category and {len(headers) - 1} values at line {line}")
        categories.append(row[0].strip())
        values.append([finite_number(value, line) for value in row[1:]])
    if not categories or len(categories) != len(set(categories)):
        raise ValueError("Bar CSV needs at least one row with unique category labels")
    return headers, categories, values


def read_distributions(data: bytes):
    reader = csv.DictReader(data.decode("utf-8-sig").splitlines())
    if not reader.fieldnames or not {"series", "value"}.issubset(reader.fieldnames):
        raise ValueError("Distribution CSV must contain series,value columns")
    groups = {}
    for line, row in enumerate(reader, 2):
        name = (row.get("series") or "").strip()
        if not name:
            raise ValueError(f"Empty series label at line {line}")
        groups.setdefault(name, []).append(finite_number(row.get("value"), line))
    if not groups or len(groups) > 6:
        raise ValueError("Distribution CSV needs one to six non-empty series")
    return reader.fieldnames, groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--chart-type", required=True, choices=("bar", "boxplot", "violin"))
    parser.add_argument("--bar-mode", choices=("grouped", "stacked"), default="grouped")
    parser.add_argument("--category-label", default="Category")
    parser.add_argument("--value-label", default="Value")
    parser.add_argument("--title", default="")
    parser.add_argument("--source-kind", required=True, choices=("experiment", "public", "simulation"))
    parser.add_argument("--source-reference", required=True)
    parser.add_argument("--source-note", default="")
    parser.add_argument("--font-family", default="Arial")
    parser.add_argument("--palette-file", type=Path, default=PALETTE_PATH)
    parser.add_argument("--width-mm", type=float, default=120)
    parser.add_argument("--height-mm", type=float, default=82)
    parser.add_argument("--text-size-pt", type=float, default=8)
    args = parser.parse_args()

    input_path, output_path = args.input.resolve(), args.out.resolve()
    if not input_path.is_file() or output_path.exists():
        parser.error("Input must exist and output directory must be new")
    if not output_path.parent.exists():
        parser.error("Output parent directory must exist")
    if not all(math.isfinite(value) and value > 0 for value in (args.width_mm, args.height_mm, args.text_size_pt)):
        parser.error("Figure dimensions and text size must be finite and positive")
    try:
        input_data = input_path.read_bytes()
        palette_data = args.palette_file.read_bytes()
        palette = json.loads(palette_data)
        if args.chart_type == "bar":
            headers, categories, values = read_bar(input_data)
            groups = None
        else:
            headers, groups = read_distributions(input_data)
            categories, values = list(groups), None
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))
    if len(palette.get("colors", [])) < max(len(categories), len(headers) - 1):
        parser.error("The selected palette does not contain enough series colors")
    if args.chart_type == "violin" and any(len(group) < 2 for group in groups.values()):
        parser.error("Violin plots need at least two raw observations in every series")
    if args.chart_type == "bar" and args.bar_mode == "stacked" and any(value < 0 for row in values for value in row):
        parser.error("Stacked bars require non-negative values; use grouped bars for signed data")

    matplotlib.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": [args.font_family, "DejaVu Sans"],
        "font.size": args.text_size_pt, "axes.labelsize": args.text_size_pt,
        "axes.titlesize": args.text_size_pt, "xtick.labelsize": max(5, args.text_size_pt - 1),
        "ytick.labelsize": max(5, args.text_size_pt - 1), "axes.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42,
        "ps.fonttype": 42, "svg.fonttype": "none",
    })
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".comparison-plot-", dir=output_path.parent) as temp:
        stage = Path(temp) / "artifact"
        stage.mkdir()
        fig, ax = plt.subplots(figsize=(args.width_mm / 25.4, args.height_mm / 25.4))
        colors = [entry["hex"] for entry in palette["colors"]]
        if args.chart_type == "bar":
            series_count, category_count = len(headers) - 1, len(categories)
            positions = list(range(category_count))
            if args.bar_mode == "stacked":
                base = [0.0] * category_count
                for series in range(series_count):
                    current = [row[series] for row in values]
                    ax.bar(positions, current, bottom=base, color=colors[series], label=headers[series + 1], width=0.72)
                    base = [old + new for old, new in zip(base, current)]
            else:
                bar_width = 0.8 / series_count
                for series in range(series_count):
                    offset = (series - (series_count - 1) / 2) * bar_width
                    ax.bar([pos + offset for pos in positions], [row[series] for row in values],
                           color=colors[series], label=headers[series + 1], width=bar_width * 0.92)
            ax.set_xticks(positions, categories)
            if series_count > 1:
                ax.legend(frameon=False)
        else:
            names = list(groups)
            data = [groups[name] for name in names]
            if args.chart_type == "boxplot":
                result = ax.boxplot(data, patch_artist=True, medianprops={"color": "#202020", "linewidth": 1.2})
                for patch, color in zip(result["boxes"], colors):
                    patch.set_facecolor(color)
                    patch.set_alpha(0.72)
            else:
                result = ax.violinplot(data, showmedians=True, showextrema=True)
                for body, color in zip(result["bodies"], colors):
                    body.set_facecolor(color)
                    body.set_edgecolor("#FFFFFF")
                    body.set_alpha(0.78)
                result["cmedians"].set_color("#202020")
                for position, observations in enumerate(data, 1):
                    offsets = [position + ((index % 5) - 2) * 0.025 for index in range(len(observations))]
                    ax.scatter(offsets, observations, s=12, color="#202020", alpha=0.52, zorder=3)
            ax.set_xticks(range(1, len(names) + 1), names)
        ax.set_xlabel(args.category_label if args.chart_type == "bar" else "Series")
        ax.set_ylabel(args.value_label)
        if args.title:
            ax.set_title(args.title, loc="left")
        ax.tick_params(length=2.5, width=0.6)
        fig.subplots_adjust(left=0.16, right=0.98, top=0.90 if args.title else 0.98, bottom=0.18)
        for extension, options in (("svg", {}), ("pdf", {}), ("png", {"dpi": 300})):
            fig.savefig(stage / f"figure.{extension}", **options)
        plt.close(fig)
        (stage / "input.csv").write_bytes(input_data)
        script_data = Path(__file__).read_bytes()
        (stage / "comparison_plot.py").write_bytes(script_data)
        (stage / "series_palette_6.json").write_bytes(palette_data)
        provenance = {
            "template": f"{args.chart_type}-comparison-v0.1", "created": date.today().isoformat(),
            "source_kind": args.source_kind, "source_reference": args.source_reference,
            "source_note": args.source_note, "input_file": input_path.name,
            "input_sha256": sha256(input_data), "script_sha256": sha256(script_data),
            "palette_file": "series_palette_6.json", "palette_sha256": sha256(palette_data),
            "columns": headers, "rows": len(categories if args.chart_type == "bar" else sum((v for v in groups.values()), [])),
            "transformation": "direct values, no aggregation" if args.chart_type == "bar" else "raw observations summarized by the selected distribution statistic",
            "summary": "median, quartiles, and observed outliers" if args.chart_type == "boxplot" else "kernel density and median" if args.chart_type == "violin" else None,
            "bar_mode": args.bar_mode if args.chart_type == "bar" else None,
            "size_mm": {"width": args.width_mm, "height": args.height_mm},
            "text_size_pt": args.text_size_pt, "matplotlib_version": matplotlib.__version__,
        }
        (stage / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.rename(output_path)
    print(f"Created {output_path}")


if __name__ == "__main__":
    main()
