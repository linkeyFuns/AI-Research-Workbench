"""Resolve the figure style a bound standard asks for.

Generation should apply the standard's stated limits instead of producing a
default style and letting the compliance check report the mismatch. Where the
standard's requirements cannot be met — for example a font list with no
CJK-capable family while the figure carries Chinese text — the conflict is
recorded rather than silently resolved.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .standards import StandardRecord

# Families the toolkit itself can use to render Chinese text.
CJK_FAMILIES = ("Microsoft YaHei", "Noto Sans CJK SC", "SimHei", "Arial Unicode MS")

# A standard names a family; the machine may only have the vendor's equivalent.
TEXT_FONT_ALIASES: dict[str, tuple[str, ...]] = {
    "Times": ("Times New Roman",),
    "Helvetica": ("Arial", "Helvetica Neue", "Nimbus Sans"),
    "Courier": ("Courier New",),
}

# These render glyphs, not running text, and must never be the label font.
SYMBOL_ONLY_FONTS = {"symbol", "segoe ui symbol", "wingdings", "webdings",
                     "zapf dingbats", "marlett"}


def is_text_font(name: str) -> bool:
    return name.strip().lower() not in SYMBOL_ONLY_FONTS


def text_font_candidates(name: str) -> tuple[str, ...]:
    """Every installed family name that satisfies a standard's stated family."""
    return (name,) + TEXT_FONT_ALIASES.get(name, ())

# Tick labels are rendered one point below the base size by the templates, so
# the base size must leave room for them inside the standard's range.
TICK_OFFSET_PT = 1.0


@dataclass
class FigureStyle:
    font_family: str | None = None
    text_size_pt: float | None = None
    width_mm: float | None = None
    limitations: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, object]:
        return {
            "font_family": self.font_family,
            "text_size_pt": self.text_size_pt,
            "width_mm": self.width_mm,
            "limitations": list(self.limitations),
        }


def _installed_fonts() -> set[str]:
    try:
        from matplotlib import font_manager
    except ImportError:
        return set()
    return {font.name for font in font_manager.fontManager.ttflist}


def _base_text_size(low: float, high: float) -> float:
    """Pick a base size whose tick labels also stay inside the stated range."""
    lowest = low + TICK_OFFSET_PT
    if lowest > high:
        return high
    return round(lowest, 1)


def resolve(standard: StandardRecord | None, *, needs_cjk: bool,
            installed: set[str] | None = None) -> FigureStyle:
    """Turn a standard's stated figure limits into concrete style values.

    ``installed`` overrides the machine's font inventory, which keeps the
    decision testable on a host that lacks the fonts.
    """
    style = FigureStyle()
    if standard is None or standard.figure is None:
        return style
    figure = standard.figure
    if installed is None:
        installed = _installed_fonts()

    if figure.vector_font_families:
        text_families = [name for name in figure.vector_font_families if is_text_font(name)]
        cjk_capable = [name for name in figure.vector_font_families
                       if name in CJK_FAMILIES and name in installed]
        if needs_cjk and not cjk_capable:
            style.limitations.append(
                f"规范 {standard.id} 允许的字体族（{', '.join(figure.vector_font_families)}）"
                "不含可渲染中文的字体；图件保留中文字体以保证可读，字体族不符合该规范。"
            )
        else:
            # When the figure carries Chinese text, a family that can render it
            # outranks the first Latin family in the list.
            ordered = cjk_capable + text_families if needs_cjk else text_families
            chosen = None
            for family in ordered:
                for candidate in text_font_candidates(family):
                    if candidate in installed:
                        chosen = candidate
                        break
                if chosen:
                    break
            if chosen:
                style.font_family = chosen
            else:
                style.limitations.append(
                    f"规范 {standard.id} 要求的正文字体族在本机均未安装："
                    f"{', '.join(text_families)}；图件使用工具链默认字体。"
                )

    if figure.text_size_pt is not None:
        low, high = figure.text_size_pt
        style.text_size_pt = _base_text_size(low, high)

    if figure.single_column_width_mm is not None:
        style.width_mm = figure.single_column_width_mm
    elif figure.maximum_width_mm is not None:
        style.width_mm = figure.maximum_width_mm

    return style


def apply_to_task(task: dict, style: FigureStyle, *, figure_types: set[str]) -> dict:
    """Return a copy of ``task`` with the resolved style applied to figure outputs.

    Values the task already states are left alone: an explicit choice in the
    task file outranks the standard's typical value.
    """
    updated = {**task, "outputs": []}
    for item in task.get("outputs", []):
        entry = dict(item)
        if entry.get("type") in figure_types:
            if style.font_family and not entry.get("font_family"):
                entry["font_family"] = style.font_family
            if style.text_size_pt is not None and entry.get("text_size_pt") is None:
                entry["text_size_pt"] = style.text_size_pt
            if style.width_mm is not None and entry.get("width_mm") is None:
                entry["width_mm"] = style.width_mm
        updated["outputs"].append(entry)
    return updated


def task_needs_cjk(task: dict) -> bool:
    """Whether the task's visible text carries Chinese characters."""
    import re

    text = " ".join(str(task.get(key, "")) for key in ("title", "authors", "purpose", "audience"))
    for item in task.get("outputs", []):
        text += " " + " ".join(str(value) for value in item.values() if isinstance(value, str))
    return bool(re.search(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", text))


__all__ = ["FigureStyle", "resolve", "apply_to_task", "task_needs_cjk", "CJK_FAMILIES",
           "TEXT_FONT_ALIASES", "SYMBOL_ONLY_FONTS", "is_text_font", "text_font_candidates"]
