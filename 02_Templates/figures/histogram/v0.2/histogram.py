"""Plot grouped raw-count histograms using explicit, equal-width bin edges."""

import argparse
import bisect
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


PALETTE_PATH = Path(__file__).resolve().parents[2] / "multipanel_lines" / "series_palette_6.json"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_csv(data: bytes):
    """Read values without reordering or silently dropping rows."""
    try:
        reader = csv.DictReader(data.decode("utf-8-sig").splitlines())
    except UnicodeDecodeError as error:
        raise ValueError("CSV must use UTF-8 encoding") from error
    headers = reader.fieldnames
    if not headers or len(headers) != len(set(headers)) or not {"series", "value"}.issubset(headers):
        raise ValueError("CSV must have unique headers and include series,value")
    rows = []
    for line_number, row in enumerate(reader, start=2):
        if None in row:
            raise ValueError(f"Unexpected extra field at line {line_number}")
        name = (row.get("series") or "").strip()
        if not name:
            raise ValueError(f"Empty series name at line {line_number}")
        try:
            value = float(row["value"])
        except (TypeError, ValueError) as error:
            raise ValueError(f"value must be numeric at line {line_number}") from error
        if not math.isfinite(value):
            raise ValueError(f"value must be finite at line {line_number}")
        rows.append({"series": name, "value": value})
    if not rows:
        raise ValueError("CSV must contain at least one observation")
    names = list(dict.fromkeys(row["series"] for row in rows))
    if len(names) > 6:
        raise ValueError("At most 6 series are supported by the bundled discrete palette")
    return headers, rows, names


def parse_bin_edges(text: str) -> list[float]:
    """Parse comma-separated, finite, strictly increasing bin edges."""
    try:
        edges = [float(part.strip()) for part in text.split(",")]
    except ValueError as error:
        raise ValueError("bin edges must be comma-separated numbers") from error
    if len(edges) < 2 or not all(math.isfinite(edge) for edge in edges):
        raise ValueError("at least two finite bin edges are required")
    if any(right <= left for left, right in zip(edges, edges[1:])):
        raise ValueError("bin edges must be strictly increasing")
    validate_uniform_edges(edges)
    return edges


def validate_uniform_edges(edges: list[float]) -> None:
    """Count histograms require uniform bins to keep bin widths comparable."""
    if len(edges) < 2:
        raise ValueError("at least two bin edges are required")
    widths = [right - left for left, right in zip(edges, edges[1:])]
    reference = widths[0]
    if not all(math.isclose(width, reference, rel_tol=1e-9, abs_tol=1e-12) for width in widths[1:]):
        raise ValueError("raw-count histograms require equal-width bins")


def validate_range(values: list[float], edges: list[float]) -> None:
    if not values:
        raise ValueError("each histogram series must have at least one observation")
    if min(values) < edges[0] or max(values) > edges[-1]:
        raise ValueError("bin edges must enclose every observation; values are never dropped")


def count_bins(values: list[float], edges: list[float]) -> list[int]:
    """Count left-closed bins; the final bin also includes its right edge."""
    validate_uniform_edges(edges)
    validate_range(values, edges)
    counts = [0] * (len(edges) - 1)
    for value in values:
        index = len(counts) - 1 if value == edges[-1] else bisect.bisect_right(edges, value) - 1
        counts[index] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 CSV with series,value columns")
    parser.add_argument("--out", required=True, type=Path, help="new output directory; must not exist")
    parser.add_argument("--bin-edges", required=True, help="comma-separated, explicit equal-width bin edges")
    parser.add_argument("--value-label", required=True, help="measured quantity and unit for the value axis")
    parser.add_argument("--title", default="", help="optional figure title")
    parser.add_argument("--source-kind", choices=("experiment", "public", "simulation"), required=True)
    parser.add_argument("--source-reference", required=True, help="citation, DOI, dataset ID, or simulation record")
    parser.add_argument("--source-note", default="", help="processing and provenance note")
    parser.add_argument("--width-mm", type=float, default=120.0)
    parser.add_argument("--height-mm", type=float, default=82.0)
    parser.add_argument("--text-size-pt", type=float, default=8.0)
    parser.add_argument("--font-family", help="Optional installed font family for figure labels")
    parser.add_argument("--palette-file", type=Path, default=PALETTE_PATH,
                        help="Optional JSON series palette; defaults to the bundled palette")
    args = parser.parse_args()

    input_path, output_path = args.input.resolve(), args.out.resolve()
    if not input_path.is_file():
        parser.error(f"input file not found: {input_path}")
    if output_path.exists():
        parser.error(f"output directory already exists: {output_path}")
    if not output_path.parent.exists():
        parser.error(f"output parent directory does not exist: {output_path.parent}")
    if not args.value_label.strip() or not args.source_reference.strip():
        parser.error("value label and source reference must be non-empty")
    if not all(math.isfinite(value) and value > 0 for value in (args.width_mm, args.height_mm, args.text_size_pt)):
        parser.error("width, height, and text size must be finite positive numbers")

    try:
        input_data = input_path.read_bytes()
        headers, rows, series_names = parse_csv(input_data)
        edges = parse_bin_edges(args.bin_edges)
        palette_data = args.palette_file.read_bytes()
        palette = json.loads(palette_data)
        counts_by_series = {}
        for name in series_names:
            values = [row["value"] for row in rows if row["series"] == name]
            counts_by_series[name] = count_bins(values, edges)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
        parser.error(str(error))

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
        "svg.hashsalt": "workbench-histogram-v0.2",
        "svg.fonttype": "none",
    })

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".histogram-", dir=output_path.parent) as temp:
        stage = Path(temp)
        fig, ax = plt.subplots(figsize=(args.width_mm / 25.4, args.height_mm / 25.4))
        for index, name in enumerate(series_names):
            color = palette["colors"][index]
            ax.stairs(counts_by_series[name], edges, color=color["hex"],
                      linestyle=color["matplotlib_linestyle"], linewidth=1.35, label=name)
        ax.set_xlabel(args.value_label)
        ax.set_ylabel("Count per bin")
        if args.title:
            ax.set_title(args.title, loc="left")
        if len(series_names) > 1:
            ax.legend(frameon=False)
        ax.tick_params(length=2.5, width=0.6)
        fig.subplots_adjust(left=0.16, right=0.98, top=0.92 if args.title else 0.98, bottom=0.17)
        for extension, options in (("svg", {}), ("pdf", {}), ("png", {"dpi": 300})):
            fig.savefig(stage / f"figure.{extension}", **options)
        plt.close(fig)

        with (stage / "bin_counts.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["series", "bin_left", "bin_right", "count"])
            for name in series_names:
                for index, count in enumerate(counts_by_series[name]):
                    writer.writerow([name, edges[index], edges[index + 1], count])
        script_data = Path(__file__).read_bytes()
        (stage / "input.csv").write_bytes(input_data)
        (stage / "histogram.py").write_bytes(script_data)
        (stage / "series_palette_6.json").write_bytes(palette_data)
        provenance = {
            "template": "histogram-v0.2",
            "svg_text": "labels retained as editable text nodes",
            "created": date.today().isoformat(),
            "source_kind": args.source_kind,
            "source_reference": args.source_reference,
            "source_note": args.source_note,
            "input_file": input_path.name,
            "input_sha256": sha256(input_data),
            "script_sha256": sha256(script_data),
            "palette_sha256": sha256(palette_data),
            "columns": headers,
            "rows": len(rows),
            "series": [{"name": name, "observations": sum(counts_by_series[name])} for name in series_names],
            "bin_edges": edges,
            "bin_interval_rule": "left-closed/right-open except the last bin includes the right-most edge",
            "bin_width": edges[1] - edges[0],
            "ordinate": "raw count per bin; no probability or density normalization",
            "count_table": "bin_counts.csv",
            "transformation": "observations are counted in explicit bins; no filtering, fitting, smoothing, or normalization",
            "value_label": args.value_label,
            "size_mm": {"width": args.width_mm, "height": args.height_mm},
            "text_size_pt": args.text_size_pt,
            "matplotlib_version": matplotlib.__version__,
        }
        (stage / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.rename(output_path)
    print(f"Created {output_path}")
    print(f"Series: {len(series_names)}; observations: {len(rows)}; bins: {len(edges)-1}; excluded: 0; normalization: none")


if __name__ == "__main__":
    main()
