"""Run a reusable JSON task prepared from a research request in chat."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from datetime import date
from urllib.parse import urlsplit
from zipfile import BadZipFile
import xml.etree.ElementTree as ET

from export_svgs_with_inkscape import export_one
from research_layout import (Artwork, composite, diagram, font_family, poster, presentation, resolve_poster_layout,
                             resolve_slide_layout, resolve_theme)


ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "02_Templates/figures"
BEFORE_DOCS = {"line", "multipanel", "scatter", "histogram", "heatmap", "bar", "boxplot", "violin",
               "flow", "roadmap", "mechanism", "device", "asset"}
SCRIPTS = {
    "line": "multipanel_lines/multipanel_lines.py",
    "multipanel": "multipanel_lines/multipanel_lines.py",
    "scatter": "scatter_uncertainty/scatter_uncertainty.py",
    "histogram": "histogram/v0.2/histogram.py",
    "heatmap": "cell_map/cell_map.py",
    "bar": "comparison_plot.py",
    "boxplot": "comparison_plot.py",
    "violin": "comparison_plot.py",
}
COMMON_PLOT = ("width_mm", "text_size_pt", "source_note")
PLOT_OPTIONS = {
    "line": ("panel_height_mm", "titles"),
    "multipanel": ("panel_height_mm", "titles"),
    "scatter": ("height_mm", "title", "uncertainty_meaning", "uncertainty_reference"),
    "histogram": ("height_mm", "title", "bin_edges"),
    "heatmap": ("height_mm", "title", "color_min", "color_max", "cmap", "aspect"),
    "bar": ("height_mm", "title", "bar_mode"),
    "boxplot": ("height_mm", "title"),
    "violin": ("height_mm", "title"),
}
SOURCE_KINDS = {
    "experiment": ("实验数据", "Experimental data"),
    "public": ("公开数据", "Public data"),
    "simulation": ("模拟数据", "Simulated data"),
    "diagram": ("示意图", "Schematic"),
    "literature": ("文献改绘或引用", "Adapted or cited literature"),
    "original": ("原创素材", "Original artwork"),
    "ai_concept": ("AI 概念示意", "AI concept illustration"),
}
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,59}\Z")
RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def write_json(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value) or value.upper() in RESERVED:
        raise ValueError(f"Invalid ID: {value!r}. Use letters, digits, underscores or hyphens.")
    return value


def index_items(items):
    indexed = {}
    used = set()
    for item in items:
        key = identifier(item["id"])
        if key.lower() in used:
            raise ValueError(f"Duplicate ID: {key}")
        used.add(key.lower())
        indexed[key] = item
    return indexed


def file_digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def mm(value, minimum=25, maximum=1600):
    if type(value) not in (int, float) or not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError(f"Expected a dimension between {minimum:g} and {maximum:g} mm.")
    return value


def svg_page_size(path):
    root = ET.parse(path).getroot()
    factors = {"mm": 1, "cm": 10, "in": 25.4, "pt": 25.4 / 72, "px": 25.4 / 96, "": 25.4 / 96}

    def length(name):
        match = re.fullmatch(r"(\d+(?:\.\d*)?)\s*(mm|cm|in|pt|px)?", root.get(name, ""))
        return float(match[1]) * factors[match[2] or ""] if match else None

    width, height = length("width"), length("height")
    return [width, height] if width and height else None


def standard_for(task):
    target = task.get("target")
    if target is None:
        return {"name": "Workbench general profile", "state": "general_profile"}
    if not isinstance(target, dict) or not isinstance(target.get("name"), str) or not target["name"].strip():
        raise ValueError("The target must have a name.")
    official_url = urlsplit(target.get("official_url", ""))
    try:
        checked_on = date.fromisoformat(target.get("checked_on", ""))
    except ValueError:
        checked_on = None
    documented = bool(official_url.scheme == "https" and official_url.hostname and checked_on and target.get("requirements"))
    return {**target, "state": "requirements_recorded_for_review" if documented else "target_pending"}


def inkscape_path(explicit):
    if explicit:
        return Path(explicit).resolve(strict=True)
    local = ROOT.parent / "_local_tools/Inkscape-1.4.4/inkscape/bin/inkscape.com"
    if local.is_file():
        return local
    for candidate in ("inkscape.com", "inkscape.exe", "inkscape"):
        path = shutil.which(candidate)
        if path and Path(path).suffix.lower() not in (".bat", ".cmd"):
            return Path(path)
    return None


class Workbench:
    def __init__(self, task, task_dir, output, replacements, inkscape):
        self.task = task
        self.task_dir = task_dir
        self.output = output
        self.inputs = index_items(task.get("inputs", []))
        self.items = index_items(task["outputs"])
        if not self.items:
            raise ValueError("Request at least one output.")
        invalid = set(replacements) - self.inputs.keys()
        if invalid:
            raise ValueError(f"Input IDs not in the task: {', '.join(sorted(invalid))}")
        self.replacements = replacements
        self.inkscape = inkscape
        self.zh = task.get("language", "zh-CN").lower().startswith("zh")
        self.standard = standard_for(task)
        purpose = " ".join((str(task.get("purpose", "")), str(task.get("audience", ""))))
        self.theme = resolve_theme(task.get("theme", "auto"), purpose)
        self.output_themes = {
            key: resolve_theme(item.get("theme", self.theme.name), " ".join((purpose, str(item.get("purpose", "")))))
            for key, item in self.items.items()
        }
        self.art = {}
        self.input_paths = {}
        self.results = {key: {"id": key, "type": item["type"], "status": "pending", "issues": [], "files": []}
                        for key, item in self.items.items()}
        self.report = {
            "title": task["title"], "purpose": task.get("purpose", ""),
            "audience": task.get("audience", ""), "standard": self.standard,
            "design": {"theme": self.theme.name, "theme_label": self.theme.label,
                       "selection": "automatic" if task.get("theme") in (None, "", "auto") else "explicit",
                       "outputs": {}},
            "checks": ["input snapshots and SHA-256", "specified labels, provenance and native file generation",
                       "layout and physical dimensions when checked by the selected renderer"],
            "review_pending": ["scientific claims and source interpretation", "visual review in the target editor"],
            "inputs": {}, "outputs": list(self.results.values()),
        }

    def issue(self, key, message):
        self.results[key]["issues"].append(message)

    def save_report(self):
        statuses = [record["status"] for record in self.results.values()]
        if "pending" in statuses:
            status = "running"
        elif all(label == "failed" for label in statuses):
            status = "failed"
        elif "failed" in statuses or "partial" in statuses:
            status = "partial"
        elif "draft" in statuses or self.standard["state"] == "target_pending":
            status = "draft"
        else:
            status = "generated"
        self.report["status"] = status
        write_json(self.output / "report.json", self.report)
        heading = "生成检查" if self.zh else "Generation checks"
        lines = [f"# {heading}", "", self.task["title"], "", f"Status: {status}",
                 f"Profile: {self.standard['name']} ({self.standard['state']})", ""]
        for result in self.results.values():
            lines += [f"## {result['id']} ({result['type']})", "", f"Status: {result['status']}", ""]
            if result.get("theme_label"):
                lines += [f"- Design: {result['theme_label']} / {result.get('layout', ', '.join(result.get('layouts', [])))}"]
            lines += [f"- {path}" for path in result["files"]]
            lines += [f"- {issue}" for issue in result["issues"]]
            lines += [""]
        lines += ["## 待人工确认" if self.zh else "## Human review", "",
                  *[f"- {check}" for check in self.report["review_pending"]]]
        (self.output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def snapshot(self):
        for key, item in self.inputs.items():
            try:
                source = (self.replacements[key] if key in self.replacements
                          else self.task_dir / item["path"]).resolve(strict=True)
                if source.is_relative_to(self.output):
                    raise ValueError("Input must be outside the new output directory")
                if not source.is_file():
                    raise ValueError("Input is not a file")
                suffix = source.suffix.lower()
                if not re.fullmatch(r"\.[a-z0-9]{1,12}", suffix):
                    raise ValueError("Input needs a recognized filename extension")
                destination = self.output / "inputs" / (key + suffix)
                destination.parent.mkdir(exist_ok=True)
                shutil.copyfile(source, destination)
                self.input_paths[key] = destination
                item["path"] = destination.relative_to(self.output).as_posix()
                self.report["inputs"][key] = {
                    "file": item["path"], "original_name": source.name,
                    "sha256": file_digest(destination),
                }
            except (OSError, TypeError, KeyError, ValueError) as exc:
                supplied = self.replacements.get(key, self.task_dir / item.get("path", "")) if isinstance(item.get("path", ""), str) else self.task_dir
                item["path"] = str(supplied.resolve())
                self.report["inputs"][key] = {"error": str(exc)}
        source_palette = FIGURES / "multipanel_lines" / "series_palette_6.json"
        for key, theme in self.output_themes.items():
            if self.items[key]["type"] not in {"line", "multipanel", "scatter", "histogram", "bar", "boxplot", "violin"}:
                continue
            palette = json.loads(source_palette.read_text(encoding="utf-8"))
            palette.update(id=f"workbench-{theme.name}", theme=theme.name, theme_label=theme.label,
                           source="AI Research Workbench theme palette")
            for entry, color in zip(palette["colors"], theme.palette):
                entry["hex"] = color
            palette_path = self.output / "inputs" / f"{key}-palette.json"
            palette_path.parent.mkdir(exist_ok=True)
            write_json(palette_path, palette)
            self.report["design"]["outputs"][key] = {"theme": theme.name, "theme_label": theme.label,
                                                        "palette": palette_path.relative_to(self.output).as_posix()}
        write_json(self.output / "task.json", self.task)

    def source(self, key, item, origin=None, default_kind=None):
        origin = origin or {}
        kind = item.get("source_kind", origin.get("source_kind", default_kind))
        reference = item.get("source_reference", origin.get("source_reference", "")).strip()
        if not reference:
            self.issue(key, "来源待确认" if self.zh else "Source needs confirmation.")
            reference = "来源待确认" if self.zh else "Source pending"
        if kind not in SOURCE_KINDS:
            self.issue(key, "来源类别待确认" if self.zh else "Source kind needs confirmation.")
            label = "来源类别待确认" if self.zh else "Source kind pending"
        else:
            label = SOURCE_KINDS[kind][0 if self.zh else 1]
        return kind, reference, f"{label} · {reference}"

    def axis_label(self, key, item, axis):
        name = item.get(f"{axis}_label", "").strip()
        unit = item.get(f"{axis}_unit", "").strip()
        if not name or not unit:
            self.issue(key, f"{axis} 轴名称或单位待确认" if self.zh else f"{axis} label or unit needs confirmation.")
        return f"{name or axis} ({unit or ('单位待确认' if self.zh else 'unit pending')})"

    def export(self, key, path, dpi):
        record = self.results[key]
        if self.inkscape is None:
            self.issue(key, "Inkscape CLI unavailable; SVG was retained.")
            record["status"] = "partial"
            return
        for file_type in ("pdf", "png"):
            outcome = export_one(self.inkscape, path, path.with_suffix("." + file_type), file_type, dpi)
            record.setdefault("exports", {})[file_type] = {
                "status": outcome["status"], "stderr": outcome["stderr"], "error": outcome["error"],
            }
            if outcome["status"] != "passed":
                self.issue(key, f"{file_type.upper()} export: {outcome['error']}")
                record["status"] = "partial"

    def asset_list(self, key, ids, *, need_png=False):
        assets = []
        for asset_id in ids:
            asset = self.art.get(asset_id)
            if asset is None or (need_png and asset.png is None):
                caption = f"图件 {asset_id} 待补" if self.zh else f"Figure {asset_id} pending"
                self.issue(key, caption)
                assets.append(Artwork(None, None, caption))
            else:
                assets.append(asset)
                if self.results[asset_id]["issues"]:
                    self.issue(key, f"Figure {asset_id} has open checks." if not self.zh else f"图件 {asset_id} 有待确认事项")
        return assets

    def plot(self, key, item, folder):
        input_id = item["input"]
        path = self.input_paths[input_id]
        if path.suffix != ".csv":
            raise ValueError("Data plots require a UTF-8 CSV input.")
        kind, reference, credit = self.source(key, item, self.inputs[input_id])
        if kind not in ("experiment", "public", "simulation"):
            raise ValueError("Confirm that plotted values are experimental, public, or simulated.")
        chart = item["type"]
        if chart in {"histogram", "boxplot", "violin"}:
            axes = ("value",)
        elif chart == "heatmap":
            axes = ("x", "y", "color")
        elif chart == "bar":
            axes = ("category", "value")
        else:
            axes = ("x", "y")
        options = {axis + "_label": self.axis_label(key, item, axis) for axis in axes}
        options.update({name: item[name] for name in COMMON_PLOT + PLOT_OPTIONS[chart] if name in item})
        if "figure_width_mm" in self.standard:
            options.setdefault("width_mm", self.standard["figure_width_mm"])
        if "width_mm" in options:
            mm(options["width_mm"])
        if chart == "line":
            with path.open(encoding="utf-8-sig", newline="") as file:
                import csv

                if len(next(csv.reader(file), [])) != 2:
                    raise ValueError("A line plot expects an x column and one series. Use multipanel for several series.")
        options["font_family"] = item.get("font_family") or font_family(
            json.dumps([item, path.read_text(encoding="utf-8-sig")], ensure_ascii=False))
        if chart in {"line", "multipanel", "scatter", "histogram", "bar", "boxplot", "violin"}:
            options["palette_file"] = self.output / "inputs" / f"{key}-palette.json"
        theme = self.output_themes[key]
        if chart in {"bar", "boxplot", "violin"}:
            options["chart_type"] = chart
        if chart == "heatmap":
            options.setdefault("cmap", theme.cmap)
        options.update(source_kind=kind, source_reference=reference)
        command = [sys.executable, str(FIGURES / SCRIPTS[chart]), str(path), "--out", str(folder)]
        for name, value in options.items():
            serialized = ",".join(map(str, value)) if isinstance(value, list) else str(value)
            command.append("--" + name.replace("_", "-") + "=" + serialized)
        process = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace",
                                 env={**os.environ, "PYTHONIOENCODING": "utf-8"}, check=False)
        if process.returncode:
            reason = (process.stderr or process.stdout).strip().splitlines()
            raise ValueError(reason[-1] if reason else f"Plot command exited with {process.returncode}")
        svg, png = folder / "figure.svg", folder / "figure.png"
        if process.stderr:
            (folder / "render.log").write_text(process.stderr, encoding="utf-8")
            if re.search(r"Glyph .*missing|findfont:", process.stderr):
                self.issue(key, "Renderer reported missing glyphs or a font fallback. See render.log.")
        self.art[key] = Artwork(svg, png, item.get("caption", item.get("title", key)), credit)

    def check_files(self, key, item, folder):
        from PIL import Image

        result = self.results[key]
        stem = "poster" if item["type"] == "poster" else "figure"
        svg, png, pdf = (folder / f"{stem}.{suffix}" for suffix in ("svg", "png", "pdf"))
        checks = {}
        page = svg_page_size(svg) if svg.is_file() else None
        if page:
            checks["svg_size_mm"] = [round(value, 3) for value in page]
            expected = result.get("size_mm")
            width = None if item["type"] in {"poster", "asset"} else self.standard.get("figure_width_mm")
            if (expected and any(abs(a - b) > 0.1 for a, b in zip(page, expected))) or (
                width is not None and abs(page[0] - mm(width)) > 0.1
            ):
                self.issue(key, "SVG dimensions differ from the selected target.")
        if png.is_file():
            with Image.open(png) as image:
                checks["png_px"] = list(image.size)
                image.verify()
            if page:
                checks["effective_dpi"] = [round(px * 25.4 / size, 2) for px, size in zip(checks["png_px"], page)]
                dpi = item.get("preview_dpi", 96) if stem == "poster" else 300
                if any(abs(px - size * dpi / 25.4) > 2 for px, size in zip(checks["png_px"], page)):
                    self.issue(key, "PNG size differs from the SVG page size and requested resolution.")
        if pdf.is_file():
            try:
                import pymupdf
            except ImportError:
                checks["pdf_size"] = "not checked (PyMuPDF unavailable)"
            else:
                with pymupdf.open(pdf) as document:
                    if len(document) != 1:
                        self.issue(key, "Expected a one-page PDF for the figure or poster.")
                    else:
                        pdf_size = [value * 25.4 / 72 for value in (document[0].rect.width, document[0].rect.height)]
                        checks["pdf_size_mm"] = [round(value, 3) for value in pdf_size]
                        if page and any(abs(a - b) > 0.1 for a, b in zip(page, pdf_size)):
                            self.issue(key, "PDF and SVG page sizes differ.")
        if checks:
            result["checks"] = checks

    def generate(self, key, item):
        chart = item["type"]
        theme = self.output_themes[key]
        folder = self.output / "outputs" / key
        if chart in SCRIPTS:
            self.plot(key, item, folder)
            return
        family = font_family(json.dumps([self.task["title"], self.task.get("authors", ""), item,
                                          self.zh and "中文", [asset.credit for asset in self.art.values()]],
                                         ensure_ascii=False))
        folder.mkdir(parents=True, exist_ok=True)
        target = self.standard
        if chart in {"flow", "roadmap", "mechanism", "device"}:
            _, _, credit = self.source(key, item, default_kind="diagram")
            svg = folder / "figure.svg"
            diagram(svg, chart, item["title"], item["nodes"], item.get("edges", []), family,
                    mm(item.get("width_mm", 150)), theme=theme)
            self.export(key, svg, 300)
        elif chart == "composite":
            assets = self.asset_list(key, item["figures"])
            svg = folder / "figure.svg"
            composite(svg, assets, family, mm(item.get("width_mm", 180)), item.get("columns", 2), theme=theme)
            credit = "各面板来源见图注" if self.zh else "Sources listed by panel"
            self.export(key, svg, 300)
        elif chart == "asset":
            input_id = item["input"]
            path = self.input_paths[input_id]
            _, _, credit = self.source(key, item, self.inputs[input_id])
            svg, png = None, folder / "figure.png"
            if path.suffix == ".svg":
                from research_layout import canvas, embed_svg

                # Check portability before handing an SVG to the renderer.
                embed_svg(canvas(10, 10), path, "check-", 0, 0, 10, 10)
                svg = folder / "figure.svg"
                shutil.copyfile(path, svg)
                self.export(key, svg, 300)
            elif path.suffix in (".png", ".jpg", ".jpeg", ".tif", ".tiff"):
                from PIL import Image, ImageOps

                with Image.open(path) as image:
                    ImageOps.exif_transpose(image).convert("RGBA").save(png)
            else:
                raise ValueError("Use SVG, PNG, JPEG or TIFF for an existing figure.")
        elif chart == "poster":
            assets = self.asset_list(key, item.get("figures", []))
            size = item.get("size_mm", target.get("poster_size_mm", [841, 1189]))
            width, height = [mm(value, 100) for value in size]
            svg = folder / "poster.svg"
            poster(svg, item.get("title", self.task["title"]), item.get("authors", self.task.get("authors", "")),
                   [(entry["heading"], entry["paragraphs"]) for entry in item["sections"]],
                   assets, family, width, height, layout=item.get("layout", "auto"), theme=theme)
            self.results[key]["layout"] = resolve_poster_layout(item.get("layout", "auto"),
                                                                  item.get("title", self.task["title"]))
            dpi = item.get("preview_dpi", 96)
            if type(dpi) is not int or not 36 <= dpi <= 300:
                raise ValueError("Poster preview DPI must be an integer between 36 and 300.")
            self.results[key]["size_mm"] = [width, height]
            self.export(key, svg, dpi)
            return
        elif chart == "ppt":
            template = self.input_paths[item["template"]] if "template" in item else None
            if template and template.suffix != ".pptx":
                raise ValueError("Use an empty PPTX file as the slide master.")
            slides = [{**slide, "art": self.asset_list(key, slide.get("figures", []), need_png=True)}
                      for slide in item["slides"]]
            presentation(folder / "presentation.pptx", item.get("title", self.task["title"]),
                         item.get("authors", self.task.get("authors", "")), slides,
                         template=template, family=family, zh=self.zh, theme=theme)
            self.results[key]["layouts"] = [resolve_slide_layout(slide.get("layout", "auto"), slide)
                                              for slide in item["slides"]]
            return
        else:
            raise ValueError(f"Unknown output type: {chart}")
        png = folder / "figure.png"
        self.art[key] = Artwork(svg, png if png.is_file() else None, item.get("caption", item.get("title", key)), credit)

    def run(self):
        self.output.mkdir(parents=True, exist_ok=False)
        (self.output / "outputs").mkdir()
        self.snapshot()
        self.save_report()
        order = sorted(self.items, key=lambda key: 0 if self.items[key]["type"] in BEFORE_DOCS else 1 if self.items[key]["type"] == "composite" else 2)
        for key in order:
            item = self.items[key]
            result = self.results[key]
            folder = self.output / "outputs" / key
            try:
                self.generate(key, item)
                self.results[key]["theme"] = self.output_themes[key].name
                self.results[key]["theme_label"] = self.output_themes[key].label
                self.report["design"]["outputs"].setdefault(key, {})
                self.report["design"]["outputs"][key].update(
                    theme=self.output_themes[key].name, theme_label=self.output_themes[key].label,
                    **({"layout": self.results[key]["layout"]} if "layout" in self.results[key] else {}),
                    **({"layouts": self.results[key]["layouts"]} if "layouts" in self.results[key] else {}),
                )
                if item["type"] != "ppt":
                    self.check_files(key, item, folder)
                if key in self.art:
                    (self.output / "outputs" / key / "caption.md").write_text(self.art[key].credit + "\n", encoding="utf-8")
                if result["status"] == "pending":
                    result["status"] = "draft" if result["issues"] or self.standard["state"] == "target_pending" else "generated"
            except (KeyError, TypeError, ValueError, OSError, ImportError, IndexError,
                    AttributeError, ET.ParseError, BadZipFile) as exc:
                self.issue(key, f"{type(exc).__name__}: {exc}")
                result["status"] = "failed"
            result["files"] = sorted(path.relative_to(self.output).as_posix() for path in folder.iterdir()
                                     if path.is_file()) if folder.exists() else []
            self.save_report()
        return self.report["status"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path, help="UTF-8 JSON task")
    parser.add_argument("--out", type=Path, required=True, help="new delivery directory")
    parser.add_argument("--inkscape", help="path to the Inkscape CLI executable")
    parser.add_argument("--replace-input", metavar="ID=PATH", action="append", default=[])
    args = parser.parse_args()
    try:
        task = json.loads(args.task.read_text(encoding="utf-8-sig"))
        if task["schema_version"] != 1:
            raise ValueError("Use task schema version 1.")
        if not isinstance(task["title"], str) or not task["title"].strip():
            raise ValueError("A task needs a title.")
        replacements = {}
        for argument in args.replace_input:
            key, equal, path = argument.partition("=")
            if not equal or not path or key in replacements:
                raise ValueError("Use --replace-input ID=PATH once per replaced input.")
            replacements[identifier(key)] = Path(path)
        workbench = Workbench(task, args.task.resolve().parent, args.out.resolve(), replacements,
                              inkscape_path(args.inkscape))
        status = workbench.run()
    except (OSError, TypeError, KeyError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"status": status, "report": str(workbench.output / "report.json")}, ensure_ascii=False))
    return 1 if status in {"failed", "partial"} else 0


if __name__ == "__main__":
    raise SystemExit(main())
