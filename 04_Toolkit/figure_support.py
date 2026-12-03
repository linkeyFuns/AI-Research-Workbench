"""Small, portable Matplotlib helpers used by workbench examples."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib as mpl


def apply_figure_style(*, font: str, svg_hashsalt: str, sizes: tuple[float, float, float] = (8, 7, 6)) -> None:
    """Apply the workbench's explicit compact plotting defaults."""
    base, secondary, tick = sizes
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [font, "DejaVu Sans"],
        "font.size": base,
        "axes.labelsize": base,
        "axes.titlesize": base,
        "legend.fontsize": secondary,
        "xtick.labelsize": tick,
        "ytick.labelsize": tick,
        "axes.linewidth": 0.6,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
        "legend.frameon": False,
        "figure.dpi": 200,
        "savefig.dpi": 300,
        "savefig.bbox": None,
        "svg.hashsalt": svg_hashsalt,
        "axes.titleweight": "normal",
        "axes.titlelocation": "left",
        "axes.labelweight": "normal",
        "lines.linewidth": 1.2,
        "patch.linewidth": 0.6,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def panel_task(outline: dict, letter: str, fig_label: str = "Figure") -> str:
    panel = next(item for item in outline["panels"] if item["letter"] == letter)
    return "\n".join([
        f"## {fig_label} panel {letter}",
        f"- Role: {panel['role']}",
        f"- Chart family: {panel['chart_family']}",
        f"- Message: {panel['message']}",
        f"- Review question: {panel['ask']}",
        f"- Figure claim: {outline['claim']}",
    ])


def require_matplotlib_panel_alignment(
    fig,
    *,
    axes: list,
    panel_ids: list[str],
    column_groups: list[list[str]],
    json_out: Path,
    overlay_svg: Path | None = None,
    tolerance_pt: float = 1.5,
    strict: bool = True,
) -> dict:
    """Check shared column edges for a Matplotlib panel layout in point units."""
    if len(axes) != len(panel_ids):
        raise ValueError("axes and panel_ids must have equal lengths")
    figure_width_pt, figure_height_pt = fig.get_size_inches() * 72
    panels = []
    boxes = {}
    for panel_id, ax in zip(panel_ids, axes):
        pos = ax.get_position()
        box = [
            float(pos.x0 * figure_width_pt),
            float(pos.y0 * figure_height_pt),
            float(pos.x1 * figure_width_pt),
            float(pos.y1 * figure_height_pt),
        ]
        boxes[panel_id] = box
        panels.append({"id": panel_id, "bbox_pt": box})
    comparisons = []
    for group_id, group in enumerate(column_groups, start=1):
        selected = [boxes[item] for item in group]
        if len(selected) < 2:
            continue
        left_delta = max(box[0] for box in selected) - min(box[0] for box in selected)
        right_delta = max(box[2] for box in selected) - min(box[2] for box in selected)
        comparisons.append({
            "id": f"column-{group_id}",
            "panels": group,
            "left_edge_delta_pt": left_delta,
            "right_edge_delta_pt": right_delta,
            "max_delta_pt": max(left_delta, right_delta),
            "status": "pass" if max(left_delta, right_delta) <= tolerance_pt else "fail",
        })
    fail = sum(item["status"] == "fail" for item in comparisons)
    report = {
        "schema_version": 1,
        "applicable": True,
        "auditable": True,
        "verdict": "FAIL" if fail else "PASS",
        "backend": "workbench-matplotlib-panel-alignment",
        "summary": {"fail": fail, "warn": 0, "comparisons": len(comparisons), "exemptions": 0},
        "tolerances": {"alignment_pt": tolerance_pt, "gutter_pt": tolerance_pt},
        "layout": {
            "schema_version": 1,
            "backend": "workbench-matplotlib-panel-alignment",
            "figure": {"width_pt": float(figure_width_pt), "height_pt": float(figure_height_pt)},
            "panels": panels,
            "row_groups": [],
            "column_groups": [{"id": item["id"], "panels": item["panels"]} for item in comparisons],
            "boundary_groups": [],
            "exemptions": [],
        },
        "comparisons": comparisons,
        "findings": [item for item in comparisons if item["status"] == "fail"],
    }
    json_out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if overlay_svg is not None:
        width, height = figure_width_pt, figure_height_pt
        rects = []
        for panel in panels:
            x0, y0, x1, y1 = panel["bbox_pt"]
            rects.append(f'<rect x="{x0:.3f}" y="{height-y1:.3f}" width="{x1-x0:.3f}" height="{y1-y0:.3f}" fill="none" stroke="#c65300" stroke-width="0.75"/>')
            rects.append(f'<text x="{x0+3:.3f}" y="{height-y1+9:.3f}" font-size="7" fill="#202020">{panel["id"]}</text>')
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.3f}pt" height="{height:.3f}pt" viewBox="0 0 {width:.3f} {height:.3f}">' + "".join(rects) + "</svg>\n"
        overlay_svg.write_text(svg, encoding="utf-8")
    if strict and fail:
        raise ValueError(f"Panel edges exceed {tolerance_pt} pt: {comparisons}")
    return report
