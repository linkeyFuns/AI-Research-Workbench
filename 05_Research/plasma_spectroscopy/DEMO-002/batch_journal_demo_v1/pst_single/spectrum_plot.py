"""Plot a two-column spectrum with explicit labels and provenance."""

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import math
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def load_spectrum(path):
    return parse_spectrum(path.read_bytes())


def parse_spectrum(data):
    with io.StringIO(data.decode("utf-8-sig"), newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["wavelength", "intensity"]:
            raise ValueError("CSV header must be wavelength,intensity")
        rows = []
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"Unexpected extra columns at line {line_number}")
            try:
                x, y = float(row["wavelength"]), float(row["intensity"])
            except (ValueError, TypeError) as error:
                raise ValueError(f"Invalid numeric value at line {line_number}") from error
            if not math.isfinite(x) or not math.isfinite(y):
                raise ValueError(f"Non-finite value at line {line_number}")
            rows.append((x, y))
    if len(rows) < 2:
        raise ValueError("At least two data rows are required")
    if any(rows[i][0] >= rows[i + 1][0] for i in range(len(rows) - 1)):
        raise ValueError("Wavelength values must be strictly increasing")
    return rows


def apply_builtin_style(font, sizes=(8, 7, 6)):
    """Apply portable plotting defaults; these do not assert journal compliance."""
    base, secondary, tick = sizes
    matplotlib.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": [font, "DejaVu Sans"],
        "font.size": base, "axes.labelsize": base, "axes.titlesize": base,
        "legend.fontsize": secondary, "xtick.labelsize": tick, "ytick.labelsize": tick,
        "axes.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.size": 3, "ytick.major.size": 3,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "axes.grid": False, "legend.frameon": False, "lines.linewidth": 1.2,
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--style-kernel", type=Path, help="Optional external figure-style kernel")
    parser.add_argument("--profile", type=Path, help="Optional JSON profile for basic color and typography settings")
    parser.add_argument("--palette", type=Path, default=Path(__file__).resolve().parents[2] / "01_Design_System" / "data_plot_palette.json")
    parser.add_argument("--wavelength-unit", required=True)
    parser.add_argument("--medium", required=True, choices=["air", "vacuum", "unspecified"])
    parser.add_argument("--intensity-label", required=True)
    parser.add_argument("--source-kind", required=True, choices=["experiment", "simulation", "public"])
    parser.add_argument("--width-mm", type=float, default=150)
    parser.add_argument("--height-mm", type=float, default=85)
    parser.add_argument("--text-size-pt", type=float, help="Set all text sizes in points")
    args = parser.parse_args()

    for name, value in (("width-mm", args.width_mm), ("height-mm", args.height_mm),
                        ("text-size-pt", args.text_size_pt)):
        if value is not None and (not math.isfinite(value) or value <= 0):
            parser.error(f"{name} must be a positive finite number")

    script_data = Path(__file__).read_bytes()
    input_data = args.input.read_bytes()
    rows = parse_spectrum(input_data)
    if args.out.exists():
        raise FileExistsError("Output directory already exists; choose a new path")
    if args.style_kernel:
        kernel_data = args.style_kernel.read_bytes()
        spec = importlib.util.spec_from_file_location("figure_style_kernel", args.style_kernel)
        if spec is None or spec.loader is None:
            raise ValueError("Unable to load figure-style kernel")
        kernel = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(kernel)
        if args.style_kernel.read_bytes() != kernel_data:
            raise RuntimeError("Style kernel changed while loading; retry")
        apply_style = kernel.apply_figure_style
    else:
        kernel_data = None
        apply_style = apply_builtin_style
    profile_data = args.profile.read_bytes() if args.profile else None
    palette_data = args.palette.read_bytes()
    palette = json.loads(palette_data)
    profile = json.loads(profile_data) if profile_data else None
    if profile:
        size = profile["roles"]["body"]["font-size"]
        size = args.text_size_pt if args.text_size_pt is not None else size
        apply_style(font=profile["typography"]["font_names"][0], sizes=(size, size, size))
        ink = profile["roles"]["body"]["fill"]
        canvas = profile["roles"]["canvas"]["fill"]
        matplotlib.rcParams.update({
            "text.color": ink,
            "axes.labelcolor": ink,
            "axes.edgecolor": ink,
            "xtick.color": ink,
            "ytick.color": ink,
            "figure.facecolor": canvas,
            "axes.facecolor": canvas,
            "savefig.facecolor": canvas,
        })
    else:
        sizes = (args.text_size_pt,) * 3 if args.text_size_pt is not None else (8, 7, 6)
        apply_style(font="Times New Roman", sizes=sizes)
    matplotlib.rcParams["svg.fonttype"] = "none"
    matplotlib.rcParams["savefig.bbox"] = None

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".spectrum-", dir=args.out.parent) as temporary:
        stage = Path(temporary)
        figure, ax = plt.subplots(figsize=(args.width_mm / 25.4, args.height_mm / 25.4))
        ax.plot([row[0] for row in rows], [row[1] for row in rows], color=palette["series_primary"])
        ax.set_xlabel(f"Wavelength ({args.wavelength_unit}; {args.medium})")
        ax.set_ylabel(args.intensity_label)
        figure.tight_layout()
        for extension in ("svg", "pdf", "png"):
            figure.savefig(stage / f"spectrum.{extension}", dpi=300, bbox_inches=None)
        plt.close(figure)
        (stage / "input.csv").write_bytes(input_data)
        (stage / "spectrum_plot.py").write_bytes(script_data)
        (stage / "data_plot_palette.json").write_bytes(palette_data)
        if profile_data is not None:
            (stage / "profile.json").write_bytes(profile_data)
        if kernel_data is not None:
            (stage / "style_kernel.py").write_bytes(kernel_data)
        (stage / "provenance.txt").write_text(
            f"Input: {args.input.resolve()}\n"
            f"Input SHA-256: {hashlib.sha256(input_data).hexdigest()}\n"
            f"Source kind: {args.source_kind}\n"
            f"Wavelength unit: {args.wavelength_unit}\n"
            f"Wavelength medium: {args.medium}\n"
            f"Intensity: {args.intensity_label}\n"
            f"Figure size (mm): {args.width_mm:g} x {args.height_mm:g}\n"
            f"Text size (pt): {format(args.text_size_pt, 'g') if args.text_size_pt is not None else 'profile or default'}\n"
            f"Matplotlib version: {matplotlib.__version__}\n"
            f"Style kernel: {args.style_kernel.resolve() if args.style_kernel else 'built-in'}\n"
            f"Style kernel SHA-256: {hashlib.sha256(kernel_data).hexdigest() if kernel_data is not None else 'not applicable'}\n"
            f"Script SHA-256: {hashlib.sha256(script_data).hexdigest()}\n"
            f"Profile: {args.profile.resolve() if args.profile else 'not supplied'}\n"
            f"Profile SHA-256: {hashlib.sha256(profile_data).hexdigest() if profile_data else 'not supplied'}\n"
            f"Data palette: {args.palette.resolve()}\n"
            f"Data palette SHA-256: {hashlib.sha256(palette_data).hexdigest()}\n"
            "Processing: none; plotted input rows in their original order.\n",
            encoding="utf-8",
        )
        stage.rename(args.out)


if __name__ == "__main__":
    main()
