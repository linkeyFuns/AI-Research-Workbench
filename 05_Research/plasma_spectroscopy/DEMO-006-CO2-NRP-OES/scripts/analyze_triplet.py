from __future__ import annotations

import csv
import json
import os
from pathlib import Path
import sys

os.environ["SOURCE_DATE_EPOCH"] = "1796169600"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from PIL import Image

CASE = Path(__file__).resolve().parents[1]
ROOT = CASE.parents[2]
SOURCE = CASE / "source" / "PSST_Ceppelli_2021_Data" / "Stark"
DATA = CASE / "data"
OUT = CASE / "outputs"
OUT.mkdir(exist_ok=True)
PROFILE_PATH = ROOT / "01_Design_System" / "figure_style_profile_v1.json"
PALETTE_PATH = ROOT / "01_Design_System" / "series_palette_6.json"
sys.path.insert(0, str(ROOT / "04_Toolkit"))
from figure_support import apply_figure_style, panel_task, require_matplotlib_panel_alignment  # noqa: E402

with (CASE / "figure_outline.json").open(encoding="utf-8") as stream:
    outline = json.load(stream)
with (DATA / "NIST_OI_777_triplet.csv").open(encoding="utf-8-sig", newline="") as stream:
    line_rows = list(csv.DictReader(stream))
with (PALETTE_PATH).open(encoding="utf-8-sig") as stream:
    palette = json.load(stream)
colors = {item["id"]: item["hex"] for item in palette["colors"]}

spec_file = SOURCE / "Stark_E72_1st_pulse_oxygen_corrected_[20201125].txt"
fit_file = SOURCE / "Stark_E72_1st_pulse_oxygen_corrected_fits_[20201125].txt"
with spec_file.open(encoding="utf-8-sig", newline="") as stream:
    spectrum = list(csv.reader(stream))
with fit_file.open(encoding="utf-8-sig", newline="") as stream:
    fit_rows = list(csv.DictReader(stream))
headers = spectrum[0]
delay = "105"
if delay not in headers:
    raise ValueError(f"Delay {delay} ns absent from source spectrum")
column = headers.index(delay)
window = [
    (float(row[0]), float(row[column]))
    for row in spectrum[1:]
    if 776.4 <= float(row[0]) <= 779.2
]
if len(window) < 20:
    raise ValueError(f"Too few points in selected interval: {len(window)}")
fit = next((row for row in fit_rows if row["Delays"] == delay), None)
if fit is None:
    raise ValueError(f"No paired fit row for delay {delay} ns")
wavelength, intensity = map(np.asarray, zip(*window))
maximum_index = int(np.argmax(intensity))
peak_nm = float(wavelength[maximum_index])
peak_raw = float(intensity[maximum_index])
fit_center_nm = float(fit["center"])
fit_j1 = float(fit["j1"])
fit_j2 = float(fit["j2"])
stark_fwhm_nm = float(fit["Stark"])
fit_gamma_nm = float(fit["gamma"])
fit_amplitude = float(fit["amplitude"])
window_max = float(np.max(intensity))
relative_intensity = intensity / window_max if window_max > 0 else intensity
line_nm = [float(row["observed_wavelength_air_nm"]) for row in line_rows]
instrument_fwhm_nm = 0.29
instrument_fwhm_unc_nm = 0.01
triplet_span_nm = max(line_nm) - min(line_nm)
adjacent_spacing_nm = [line_nm[1] - line_nm[0], line_nm[2] - line_nm[1]]

# A sampling-grid screen: linearly interpolate the local baseline between the
# adjacent samples, then bound the half-prominence width by both sample gaps.
# This is an approximate QA flag, not a measured physical line width or peak rejection.
left_nm, right_nm = float(wavelength[maximum_index - 1]), float(wavelength[maximum_index + 1])
left_intensity = float(intensity[maximum_index - 1])
right_intensity = float(intensity[maximum_index + 1])
left_gap_nm, right_gap_nm = peak_nm - left_nm, right_nm - peak_nm
baseline_at_peak = left_intensity + (right_intensity - left_intensity) * left_gap_nm / (left_gap_nm + right_gap_nm)
half_prominence_level = baseline_at_peak + (peak_raw - baseline_at_peak) / 2
width_upper_bound_nm = left_gap_nm + right_gap_nm
instrument_resolution_ratio = width_upper_bound_nm / instrument_fwhm_nm
raw_maximum_audit = {
    "wavelength_nm": peak_nm,
    "intensity_source_arb": peak_raw,
    "classification": "flagged_for_manual_review_narrow_sample_relative_to_reported_response",
    "left_neighbor": {"wavelength_nm": left_nm, "intensity_source_arb": left_intensity},
    "right_neighbor": {"wavelength_nm": right_nm, "intensity_source_arb": right_intensity},
    "linearly_interpolated_baseline_at_peak_arb": baseline_at_peak,
    "adjacent_sample_half_prominence_level_arb": half_prominence_level,
    "left_gap_nm": left_gap_nm,
    "right_gap_nm": right_gap_nm,
    "width_upper_bound_nm": width_upper_bound_nm,
    "width_bound_method": "sampling-grid linear-interpolation screen: baseline is interpolated between adjacent samples at the peak wavelength; when both adjacent samples are below the resulting half-prominence level, the feature width is bounded by the sum of left and right wavelength gaps; approximate sampling bound, not a measured physical line width",
    "instrumental_triplet_fwhm_nm": instrument_fwhm_nm,
    "width_bound_to_instrument_fwhm_ratio": instrument_resolution_ratio,
    "automatic_rejection": False,
    "source_data_modified": False,
    "cause": "unclassified; raw acquisition context is required to distinguish noise, detector artifact, or other cause",
}
(OUT / "raw_sample_audit_105ns.json").write_text(json.dumps(raw_maximum_audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Save the selected source points without altering the measured intensity column.
sample_csv = DATA / "oi_triplet_E72_first_pulse_105ns_window.csv"
with sample_csv.open("w", encoding="utf-8", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["wavelength_nm_source", "intensity_arb_source", "relative_intensity_window_max"])
    writer.writerows((f"{x:.12g}", f"{y:.12g}", f"{z:.12g}") for x, y, z in zip(wavelength, intensity, relative_intensity))

summary = {
    "case_id": "DEMO-006",
    "source_spectrum": spec_file.relative_to(CASE).as_posix(),
    "source_fit_table": fit_file.relative_to(CASE).as_posix(),
    "selected_setting": {"nominal_energy_percent": 72, "pulse": "first", "delay_ns": 105},
    "selection": {"wavelength_window_nm": [776.4, 779.2], "point_count": int(len(window)), "smoothing": False, "baseline_subtraction": False},
    "observed_window_maximum": {"wavelength_nm": peak_nm, "intensity_source_arb": peak_raw, "meaning": "highest unmodified source sample in the selected display window; not accepted as a line-peak centre", "flagged_for_review": True},
    "raw_maximum_audit": raw_maximum_audit,
    "source_fit_parameters": {
        "center_nm": fit_center_nm,
        "center_semantics": "fitted triplet centre wavelength; not an individual transition wavelength or observed local maximum",
        "j1_relative_triplet_weight": fit_j1,
        "j2_relative_triplet_weight": fit_j2,
        "gamma_nm": fit_gamma_nm,
        "stark_fwhm_nm": stark_fwhm_nm,
        "amplitude_arb": fit_amplitude,
    },
    "candidate_lines": [{"species": row["species"], "wavelength_air_nm": float(row["observed_wavelength_air_nm"]), "upper_term": row["upper_term"], "lower_term": row["lower_term"]} for row in line_rows],
    "interpretation_limits": {
        "instrumental_triplet_fwhm_nm": instrument_fwhm_nm,
        "instrumental_triplet_fwhm_uncertainty_nm": instrument_fwhm_unc_nm,
        "triplet_span_nm": triplet_span_nm,
        "adjacent_component_spacing_nm": adjacent_spacing_nm,
        "fit_center_is_individual_transition_wavelength": False,
        "fit_center_definition_source": "source/PSST_Ceppelli_2021_Data/Stark/README.md",
        "triplet_weight_parameters_reported": ["j1", "j2"],
        "component_resolvability_claimed": False,
        "intensity_is_absolute": False,
    },
}
(OUT / "analysis_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(OUT / "panel_tasks.md").write_text("\n\n---\n\n".join(panel_task(outline, panel["letter"], fig_label="Figure 1") for panel in outline["panels"]), encoding="utf-8")

fig_width_mm = float(outline["width_mm"])
gap_mm = 9
fig_height_mm = sum(float(h) for h in outline["row_heights_mm"]) + gap_mm
top_h = float(outline["row_heights_mm"][0]) / fig_height_mm
bottom_h = float(outline["row_heights_mm"][1]) / fig_height_mm
bottom_y = 0.0
top_y = bottom_h + gap_mm / fig_height_mm
results = {}
for lang in ("zh", "en"):
    font = "SimHei" if lang == "zh" else "Times New Roman"
    apply_figure_style(font=font, svg_hashsalt=f"workbench-DEMO-006-{lang}", sizes=(8, 7, 6))
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    roles = profile["roles"]
    matplotlib.rcParams.update({"font.family": "sans-serif", "svg.fonttype": "none", "pdf.fonttype": 42, "savefig.bbox": None})
    fig = plt.figure(figsize=(fig_width_mm / 25.4, fig_height_mm / 25.4), dpi=300, facecolor=roles["canvas"]["fill"])
    ax_a = fig.add_axes([0, top_y, 1, top_h])
    ax_b = fig.add_axes([0, bottom_y, 1, bottom_h])
    for ax in (ax_a, ax_b):
        ax.set_facecolor(roles["canvas"]["fill"])

    # Panel a: raw measured profile, NIST component candidates, and source model centre.
    ax_a.plot(wavelength, relative_intensity, color=colors["blue"], lw=1.0, marker="o", ms=1.35, markevery=3, zorder=3)
    for n, x in enumerate(line_nm):
        ax_a.axvline(x, ymin=0.035, ymax=0.35, color=colors["orange"], lw=0.8, ls=(0, (2, 2)), zorder=1)
        ax_a.text(x, 0.37 + 0.08 * (n % 2), f"{x:.3f}", ha="center", va="bottom", fontsize=5.5, color=colors["orange"])
    ax_a.axvline(fit_center_nm, color=colors["purple"], lw=1.0, ls="--", zorder=2)
    ax_a.scatter([peak_nm], [1.0], color=colors["orange"], edgecolor="white", linewidth=0.35, marker="v", s=24, zorder=4)
    ax_a.set_xlim(776.4, 779.2)
    ax_a.set_ylim(-0.06, 1.28)
    ax_a.set_xlabel("波长 (nm)" if lang == "zh" else "Wavelength (nm)", fontsize=7)
    ax_a.set_ylabel("窗口内相对强度" if lang == "zh" else "Relative intensity in window", fontsize=7)
    ax_a.set_title("实测 O I 777 nm 候选带 · E72 首脉冲 · 105 ns" if lang == "zh" else "Measured O I 777 nm candidate band · E72 first pulse · 105 ns", loc="left", fontsize=8, color=roles["heading"]["fill"], pad=5)
    flag_text = (f"原始最高采样点 {peak_nm:.3f} nm 待复核：采样上界 <{width_upper_bound_nm:.3f} nm；仪器响应 FWHM {instrument_fwhm_nm:.2f} nm" if lang == "zh" else f"Highest raw sample {peak_nm:.3f} nm flagged: sampling bound <{width_upper_bound_nm:.3f} nm; response FWHM {instrument_fwhm_nm:.2f} nm")
    ax_a.text(0.99, 0.82, flag_text, transform=ax_a.transAxes, ha="right", va="top", fontsize=5.5, color=colors["orange"])
    ax_a.grid(axis="y", color=roles["node"]["stroke"], alpha=0.2, lw=0.45)
    ax_a.set_axisbelow(True)
    ax_a.spines["top"].set_visible(False)
    ax_a.spines["right"].set_visible(False)
    ax_a.spines["left"].set_color(roles["node"]["stroke"])
    ax_a.spines["bottom"].set_color(roles["node"]["stroke"])
    ax_a.tick_params(labelsize=6, colors=roles["secondary"]["fill"], pad=2)
    handles = [
        Line2D([], [], color=colors["blue"], marker="o", ms=3, lw=1, label="实测" if lang == "zh" else "Measured"),
        Line2D([], [], color=colors["orange"], lw=1, ls=(0, (2, 2)), label="NIST 候选分量（空气波长）" if lang == "zh" else "NIST candidates (air wavelengths)"),
        Line2D([], [], color=colors["purple"], lw=1, ls="--", label=f"数据集拟合混合中心 {fit_center_nm:.3f} nm" if lang == "zh" else f"Dataset fitted blend centre {fit_center_nm:.3f} nm"),
    ]
    ax_a.legend(handles=handles, loc="upper left", frameon=False, fontsize=5.6, ncol=3, handlelength=1.7, columnspacing=1.0)

    # Panel b: explicit resolution and attribution boundary, not a deconvolution.
    ax_b.set_xlim(777.05, 778.0)
    ax_b.set_ylim(-0.1, 1.0)
    y_line = 0.52
    ax_b.hlines(y_line, min(line_nm), max(line_nm), color=roles["secondary"]["fill"], lw=1.2)
    for n, x in enumerate(line_nm, start=1):
        ax_b.vlines(x, y_line - 0.13, y_line + 0.13, color=colors["orange"], lw=1.25)
        ax_b.text(x, y_line + 0.13, f"λ{n}  {x:.3f}", ha="center", va="bottom", fontsize=6, color=colors["orange"])
    # Show the source-reported instrument response width as a scale comparison, not a fitted spectrum.
    inst_mid = sum(line_nm) / len(line_nm)
    ax_b.plot([inst_mid - instrument_fwhm_nm / 2, inst_mid + instrument_fwhm_nm / 2], [0.23, 0.23], color=colors["teal"], lw=3, solid_capstyle="butt")
    ax_b.text(inst_mid, 0.06, f"仪器 triplet response FWHM = {instrument_fwhm_nm:.2f} ± {instrument_fwhm_unc_nm:.2f} nm" if lang == "zh" else f"Instrumental triplet response FWHM = {instrument_fwhm_nm:.2f} ± {instrument_fwhm_unc_nm:.2f} nm", ha="center", va="top", fontsize=6, color=colors["teal"])
    ax_b.axvline(fit_center_nm, color=colors["purple"], lw=1, ls="--")
    ax_b.text(fit_center_nm, 0.77, f"拟合中心 {fit_center_nm:.3f}" if lang == "zh" else f"Fit centre {fit_center_nm:.3f}", ha="center", va="bottom", fontsize=5.8, color=colors["purple"])
    ax_b.set_xlabel("空气波长 / 数据集拟合参数的显示坐标 (nm)" if lang == "zh" else "Air wavelength / dataset fit parameter coordinate (nm)", fontsize=7)
    ax_b.set_yticks([])
    
    note = "线间距 0.122、0.223 nm；跨度 0.345 nm。当前图只支持三重线带归属，不声称分辨各分量。" if lang == "zh" else "Adjacent spacings 0.122, 0.223 nm; total span 0.345 nm. This supports a triplet-band assignment, not resolution of all components."
    ax_b.text(0.5, 0.94, note, transform=ax_b.transAxes, ha="center", va="top", fontsize=5.4, color=roles["secondary"]["fill"], wrap=True)
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.spines["left"].set_visible(False)
    ax_b.spines["bottom"].set_color(roles["node"]["stroke"])
    ax_b.tick_params(axis="x", labelsize=6, colors=roles["secondary"]["fill"], pad=2)
    fig.text(0.012, 0.985, "a", weight="bold", fontsize=8, va="top", color=roles["heading"]["fill"])
    fig.text(0.012, bottom_h - 0.006, "b", weight="bold", fontsize=8, va="top", color=roles["heading"]["fill"])

    require_matplotlib_panel_alignment(fig, axes=[ax_a, ax_b], panel_ids=["a", "b"], column_groups=[["a", "b"]], json_out=OUT / f"alignment_render_{lang}.json", overlay_svg=OUT / f"alignment_render_{lang}.svg", strict=True)
    prefix = OUT / f"figure_{lang}"
    fig.savefig(prefix.with_suffix(".png"), dpi=300, facecolor=fig.get_facecolor())
    fig.savefig(prefix.with_suffix(".pdf"), facecolor=fig.get_facecolor())
    fig.savefig(prefix.with_suffix(".svg"), facecolor=fig.get_facecolor())
    Image.open(prefix.with_suffix(".png")).verify()
    plt.close(fig)
    results[lang] = {"width_mm": fig_width_mm, "height_mm": fig_height_mm, "pixel_size": [round(fig_width_mm * 300 / 25.4), round(fig_height_mm * 300 / 25.4)], "alignment_report": f"alignment_render_{lang}.json"}

for lang in ("zh", "en"):
    path = OUT / f"figure_{lang}.png"
    if not path.is_file() or path.stat().st_size < 1000:
        raise RuntimeError(f"Missing or implausibly small PNG: {path}")
(OUT / "geometry_checks.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"selected_points": len(window), "measured_maximum_nm": peak_nm, "dataset_fit_center_nm": fit_center_nm, "dataset_stark_fwhm_nm": stark_fwhm_nm, "outputs": results}, ensure_ascii=False, indent=2))


