"""Plot grouped x-y observations with optional asymmetric vertical uncertainties."""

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


PALETTE_PATH = Path(__file__).resolve().parents[1] / "multipanel_lines" / "series_palette_6.json"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_csv(data: bytes):
    text = data.decode("utf-8-sig")
    reader = csv.DictReader(text.splitlines())
    headers = reader.fieldnames
    if not headers or len(headers) != len(set(headers)):
        raise ValueError("CSV must have a header row with unique column names")
    required = {"series", "x", "y"}
    if not required.issubset(headers):
        raise ValueError("CSV must contain series, x, and y columns")
    has_low = "yerr_low" in headers
    has_high = "yerr_high" in headers
    if has_low != has_high:
        raise ValueError("yerr_low and yerr_high must either both be present or both be omitted")
    rows = []
    for line_number, row in enumerate(reader, start=2):
        if None in row:
            raise ValueError(f"Unexpected extra field at line {line_number}")
        name = (row.get("series") or "").strip()
        if not name:
            raise ValueError(f"Empty series name at line {line_number}")
        try:
            x = float(row["x"])
            y = float(row["y"])
        except (TypeError, ValueError) as error:
            raise ValueError(f"x and y must be numeric at line {line_number}") from error
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError(f"x and y must be finite at line {line_number}")
        low = high = None
        if has_low:
            low_text, high_text = (row.get("yerr_low") or "").strip(), (row.get("yerr_high") or "").strip()
            if bool(low_text) != bool(high_text):
                raise ValueError(f"Both yerr fields must be filled together, or both blank, at line {line_number}")
            if low_text:
                try:
                    low, high = float(low_text), float(high_text)
                except ValueError as error:
                    raise ValueError(f"yerr values must be numeric at line {line_number}") from error
                if not math.isfinite(low) or not math.isfinite(high) or low < 0 or high < 0:
                    raise ValueError(f"yerr values must be finite non-negative magnitudes at line {line_number}")
        rows.append({"series": name, "x": x, "y": y, "yerr_low": low, "yerr_high": high})
    if not rows:
        raise ValueError("CSV must contain at least one observation")
    series_names = list(dict.fromkeys(row["series"] for row in rows))
    if len(series_names) > 6:
        raise ValueError("At most 6 series are supported by the bundled palette")
    return headers, rows, series_names, has_low


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="long-form UTF-8 CSV with series, x, y and optional yerr columns")
    parser.add_argument("--out", required=True, type=Path, help="new output directory; must not already exist")
    parser.add_argument("--x-label", help="x-axis meaning and unit")
    parser.add_argument("--y-label", help="y-axis meaning and unit")
    parser.add_argument("--title", default="", help="optional figure title")
    parser.add_argument("--uncertainty-meaning", help="required when any yerr values are supplied; e.g. SD, SEM, CI")
    parser.add_argument("--uncertainty-reference", help="source for how the yerr values were derived")
    parser.add_argument("--source-kind", choices=("experiment", "public", "simulation"), required=True)
    parser.add_argument("--source-reference", default="not supplied", help="citation, DOI, dataset ID, or project record")
    parser.add_argument("--source-note", default="", help="brief provenance or processing note")
    parser.add_argument("--width-mm", type=float, default=120.0)
    parser.add_argument("--height-mm", type=float, default=82.0)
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
    if not output_path.parent.exists():
        parser.error(f"output parent directory does not exist: {output_path.parent}")
    if not all(math.isfinite(x) and x > 0 for x in (args.width_mm, args.height_mm, args.text_size_pt)):
        parser.error("width, height, and text size must be finite positive numbers")

    try:
        input_data = input_path.read_bytes()
        headers, rows, series_names, has_yerr = parse_csv(input_data)
        palette_data = args.palette_file.read_bytes()
        palette = json.loads(palette_data)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
        parser.error(str(error))

    any_yerr = any(row["yerr_low"] is not None for row in rows)
    if any_yerr and (not args.uncertainty_meaning or not args.uncertainty_reference):
        parser.error("yerr values require both --uncertainty-meaning and --uncertainty-reference")
    if any_yerr and not has_yerr:
        parser.error("uncertainty metadata was supplied but the CSV has no yerr columns")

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
        "svg.fonttype": "none",
    })

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".scatter-uncertainty-", dir=output_path.parent) as temp:
        stage = Path(temp)
        fig, ax = plt.subplots(figsize=(args.width_mm / 25.4, args.height_mm / 25.4))
        series_metadata = []
        for index, name in enumerate(series_names):
            group = [row for row in rows if row["series"] == name]
            color = palette["colors"][index]["hex"]
            has_group_yerr = any(row["yerr_low"] is not None for row in group)
            kwargs = {"fmt": "o", "linestyle": "none", "markersize": 4.0, "color": color,
                      "label": name, "capsize": 2.0, "elinewidth": 0.8, "markeredgewidth": 0.6}
            if has_group_yerr:
                if any(row["yerr_low"] is None for row in group):
                    parser.error(f"series {name!r} mixes rows with and without uncertainty; split or clarify the input")
                kwargs["yerr"] = [[row["yerr_low"] for row in group], [row["yerr_high"] for row in group]]
            ax.errorbar([row["x"] for row in group], [row["y"] for row in group], **kwargs)
            series_metadata.append({"name": name, "rows": len(group), "has_y_uncertainty": has_group_yerr})
        ax.set_xlabel(args.x_label or "x (meaning/unit not supplied)")
        ax.set_ylabel(args.y_label or "y (meaning/unit not supplied)")
        if args.title:
            ax.set_title(args.title, loc="left")
        if len(series_names) > 1:
            ax.legend(frameon=False)
        ax.tick_params(length=2.5, width=0.6)
        fig.subplots_adjust(left=0.16, right=0.98, top=0.92 if args.title else 0.98, bottom=0.16)
        for extension, options in (("svg", {}), ("pdf", {}), ("png", {"dpi": 300})):
            fig.savefig(stage / f"figure.{extension}", **options)
        plt.close(fig)

        script_data = Path(__file__).read_bytes()
        (stage / "input.csv").write_bytes(input_data)
        (stage / "scatter_uncertainty.py").write_bytes(script_data)
        (stage / "series_palette_6.json").write_bytes(palette_data)
        provenance = {
            "template": "scatter-uncertainty-v0.2",
            "created": date.today().isoformat(),
            "source_kind": args.source_kind,
            "source_reference": args.source_reference,
            "source_note": args.source_note,
            "input_file": input_path.name,
            "input_sha256": sha256(input_data),
            "script_sha256": sha256(script_data),
            "palette_file": "series_palette_6.json",
            "palette_sha256": sha256(palette_data),
            "columns": headers,
            "x_label": args.x_label or "meaning/unit not supplied; replace before scientific use",
            "y_label": args.y_label or "meaning/unit not supplied; replace before scientific use",
            "series": series_metadata,
            "rows": len(rows),
            "uncertainty": {
                "columns": ["yerr_low", "yerr_high"] if has_yerr else [],
                "meaning": args.uncertainty_meaning or "not supplied",
                "reference": args.uncertainty_reference or "not supplied",
                "interpretation": "Input magnitudes plotted as supplied; no SD/SEM/CI interpretation is inferred.",
            },
            "transformation": "none; x, y, and supplied yerr magnitudes plotted without sorting, fitting, aggregation, or filtering",
            "size_mm": {"width": args.width_mm, "height": args.height_mm},
            "text_size_pt": args.text_size_pt,
            "svg_text_policy": "svg.fonttype=none; Matplotlib text labels are emitted as editable SVG text elements.",
            "matplotlib_version": matplotlib.__version__,
        }
        (stage / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.rename(output_path)
    print(f"Created {output_path}")
    print(f"Series: {len(series_names)}; rows: {len(rows)}; y uncertainty: {'yes' if any_yerr else 'no'}; transformations: none")


if __name__ == "__main__":
    main()
