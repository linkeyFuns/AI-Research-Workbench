"""Generate a peak-normalized comparison of three theoretical line profiles."""

import argparse
import hashlib
import json
import platform
import runpy
from pathlib import Path

import matplotlib as mpl
import numpy as np
import scipy
from scipy.optimize import brentq
from scipy.special import voigt_profile

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont


TEXT = {
    "zh": ("理论谱线形状", "线性坐标", "对数坐标", "波长偏移 (nm)", "峰值归一化强度", ("高斯", "洛伦兹", "Voigt")),
    "en": ("Theoretical line profiles", "Linear scale", "Log scale", "Wavelength offset (nm)", "Peak-normalized intensity", ("Gaussian", "Lorentzian", "Voigt")),
}
LOG_FLOOR = 1e-5


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def profiles(width):
    half_width = width / 2
    sigma = width / (2 * np.sqrt(2 * np.log(2)))

    # Fix sigma/gamma at 1 for the illustrative Voigt curve, then scale both
    # parameters by the factor required to reach the selected FWHM.
    zero = voigt_profile(0.0, 1.0, 1.0)
    unit_half = brentq(lambda x: voigt_profile(x, 1.0, 1.0) / zero - 0.5, 0, 10)
    mixed_width = half_width / unit_half
    mixed_peak = voigt_profile(0.0, mixed_width, mixed_width)
    models = (
        lambda x: np.exp(-0.5 * (x / sigma) ** 2),
        lambda x: 1 / (1 + (x / half_width) ** 2),
        lambda x: voigt_profile(x, mixed_width, mixed_width) / mixed_peak,
    )
    parameters = {"gaussian_sigma_nm": sigma, "lorentzian_gamma_nm": half_width,
                  "voigt_sigma_nm": mixed_width, "voigt_gamma_nm": mixed_width}
    return models, parameters


def render(language, x, curves, style, apply_style, audit_alignment, output):
    title, linear, log, xlabel, ylabel, labels = TEXT[language]
    font = style["fonts"][language]
    findfont(FontProperties(family=font), fallback_to_default=False)
    apply_style(font=font, sizes=tuple(style["font_sizes_pt"]))
    mpl.rcParams.update({"svg.fonttype": "none", "savefig.bbox": None, "axes.unicode_minus": False})
    fig, axes = plt.subplots(1, 2, figsize=(150 / 25.4, 67 / 25.4))
    fig.subplots_adjust(left=0.12, right=0.97, bottom=0.20, top=0.72, wspace=0.43)
    fig.suptitle(title, y=0.976, fontsize=style["font_sizes_pt"][0])
    for index, (axis, subtitle) in enumerate(zip(axes, (linear, log))):
        axis.set_title(subtitle, loc="left", pad=6)
        axis.text(-0.14, 1.035, "ab"[index], transform=axis.transAxes,
                  fontsize=9, fontweight="bold", va="bottom", ha="left")
        for series, label, values in zip(style["series"], labels, curves.T):
            visible = np.ma.masked_less(values, LOG_FLOOR) if index == 1 else values
            axis.plot(x, visible, color=series["color"], linestyle=series["linestyle"], label=label)
        axis.set(xlim=(-4.05, 4.05), xticks=[-4, -2, 0, 2, 4], xlabel=xlabel, ylabel=ylabel)
    axes[0].set(ylim=(-0.035, 1.06), yticks=[0, 0.25, 0.5, 0.75, 1])
    axes[1].set(yscale="log", ylim=(LOG_FLOOR, 1.5))
    axes[1].set_yticks([LOG_FLOOR, 1e-4, 1e-3, 1e-2, 1e-1, 1],
                      labels=["0.00001", "0.0001", "0.001", "0.01", "0.1", "1"])
    handles, legend_labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, legend_labels, loc="upper center", bbox_to_anchor=(0.5, 0.902), ncol=3,
               handlelength=3.0, columnspacing=1.45)
    stem = f"line_profiles_{language}"
    audit_alignment(fig, json_out=output / f"{stem}_alignment.json", require_panel_labels=True, strict=True)
    for extension in ("svg", "pdf", "png"):
        fig.savefig(output / f"{stem}.{extension}", dpi=300)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--style-kernel", type=Path, help="Optional Matplotlib style helper override")
    parser.add_argument("--alignment-audit", type=Path, help="Optional panel-alignment audit override")
    parser.add_argument("--font-zh", help="Optional Chinese font family override for this run")
    parser.add_argument("--font-en", help="Optional English font family override for this run")
    args = parser.parse_args()
    workbench_root = Path(__file__).resolve().parents[4]
    vendor = workbench_root / "04_Toolkit" / "vendor"
    args.style_kernel = args.style_kernel or vendor / "figure-style" / "kernel.py"
    args.alignment_audit = args.alignment_audit or vendor / "nature-figure" / "audit_panel_alignment.py"
    style_path = Path(__file__).with_name("data_style.json")
    style = json.loads(style_path.read_text(encoding="utf-8"))
    if args.font_zh:
        style["fonts"]["zh"] = args.font_zh
    if args.font_en:
        style["fonts"]["en"] = args.font_en
    apply_style = runpy.run_path(str(args.style_kernel))["apply_figure_style"]
    audit_alignment = runpy.run_path(str(args.alignment_audit))["require_matplotlib_panel_alignment"]
    args.out.mkdir(parents=True, exist_ok=False)
    width = 1.0
    models, parameters = profiles(width)
    x = np.linspace(-4.0, 4.0, 1601)
    curves = np.column_stack([model(x) for model in models])
    np.savetxt(args.out / "profiles.csv", np.column_stack([x, curves]), delimiter=",", comments="",
               header="wavelength_offset_nm,gaussian,lorentzian,voigt", fmt="%.16g")
    metadata = {
        "data_kind": "theoretical_simulation", "center_offset_nm": 0.0,
        "target_fwhm_nm": width, "log_display_floor": LOG_FLOOR, "normalization": "divide by peak",
        "parameters": parameters,
        "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
        "matplotlib": mpl.__version__, "font_families": style["fonts"],
        "sha256": {"source": digest(Path(__file__)), "data_style": digest(style_path),
                   "style_kernel": digest(args.style_kernel), "alignment_audit": digest(args.alignment_audit),
                   "profiles.csv": digest(args.out / "profiles.csv")},
    }
    (args.out / "provenance.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    for language in TEXT:
        render(language, x, curves, style, apply_style, audit_alignment, args.out)


if __name__ == "__main__":
    main()
