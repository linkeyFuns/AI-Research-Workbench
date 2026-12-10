"""Standard-driven figure style: fonts, sizes and the CJK conflict."""

from __future__ import annotations

import pytest

from research_workbench.figure_style import (CJK_FAMILIES, FigureStyle, apply_to_task,
                                             is_text_font, resolve, task_needs_cjk,
                                             text_font_candidates)
from research_workbench.standards import FigureConstraint, StandardRecord


# A fixed inventory keeps these decisions independent of the host.
INSTALLED = {"Times New Roman", "Arial", "Courier New", "Symbol", "Microsoft YaHei"}


def standard(**figure) -> StandardRecord:
    return StandardRecord(
        id="test-standard", source_file="memory", name="Test", publisher="P", scope="s",
        verified_date="2026-12-10", official_url="https://example.org",
        source_location="Figures", figure=FigureConstraint(**figure),
    )


def test_symbol_fonts_are_never_used_for_labels():
    assert not is_text_font("Symbol")
    assert not is_text_font("Wingdings")
    assert is_text_font("Times")


def test_vendor_equivalents_count_as_the_stated_family():
    assert "Times New Roman" in text_font_candidates("Times")
    assert "Arial" in text_font_candidates("Helvetica")
    assert "Courier New" in text_font_candidates("Courier")


def test_resolve_picks_an_installed_equivalent_and_skips_symbols():
    style = resolve(standard(vector_font_families=["Times", "Helvetica", "Courier", "Symbol"],
                             text_size_pt=(8.0, 12.0), single_column_width_mm=85),
                    needs_cjk=False, installed=INSTALLED)
    assert style.font_family == "Times New Roman"
    assert style.limitations == []


def test_base_size_leaves_room_for_tick_labels():
    """Templates render ticks one point below the base size."""
    style = resolve(standard(text_size_pt=(8.0, 12.0)), needs_cjk=False, installed=INSTALLED)
    assert style.text_size_pt == 9.0
    style = resolve(standard(text_size_pt=(5.0, 7.0)), needs_cjk=False, installed=INSTALLED)
    assert style.text_size_pt == 6.0


def test_narrow_range_cannot_fit_both_sizes():
    style = resolve(standard(text_size_pt=(8.0, 8.5)), needs_cjk=False, installed=INSTALLED)
    assert style.text_size_pt == 8.5


def test_cjk_conflict_is_recorded_not_silently_resolved():
    style = resolve(standard(vector_font_families=["Times", "Helvetica", "Courier", "Symbol"]),
                    needs_cjk=True, installed=INSTALLED)
    assert style.font_family is None
    assert style.limitations
    assert "不含可渲染中文的字体" in style.limitations[0]


def test_cjk_capable_family_is_preferred_when_cjk_is_needed():
    style = resolve(standard(vector_font_families=["Times", "Microsoft YaHei"]),
                    needs_cjk=True, installed=INSTALLED)
    assert style.font_family == "Microsoft YaHei"
    assert style.limitations == []


def test_missing_fonts_are_reported():
    style = resolve(standard(vector_font_families=["Nonexistent Face"]),
                    needs_cjk=False, installed=INSTALLED)
    assert style.font_family is None
    assert any("未安装" in note for note in style.limitations)


def test_standard_without_figure_rules_changes_nothing():
    assert resolve(None, needs_cjk=False, installed=INSTALLED) == FigureStyle()
    assert resolve(StandardRecord(id="plain", source_file="m", name="P", publisher="P",
                                  scope="s", verified_date="2026-12-10",
                                  official_url="https://example.org", source_location="S"),
                   needs_cjk=False, installed=INSTALLED) == FigureStyle()


def test_apply_to_task_only_touches_figure_outputs():
    task = {
        "outputs": [
            {"id": "a", "type": "multipanel", "input": "x"},
            {"id": "b", "type": "ppt", "slides": []},
        ]
    }
    style = FigureStyle(font_family="Times New Roman", text_size_pt=9.0, width_mm=85.0)
    styled = apply_to_task(task, style, figure_types={"multipanel"})
    assert styled["outputs"][0]["font_family"] == "Times New Roman"
    assert "font_family" not in styled["outputs"][1]


def test_explicit_task_values_are_not_overridden():
    task = {"outputs": [{"id": "a", "type": "line", "input": "x",
                         "font_family": "Courier New", "text_size_pt": 11.0, "width_mm": 120.0}]}
    style = FigureStyle(font_family="Times New Roman", text_size_pt=9.0, width_mm=85.0)
    styled = apply_to_task(task, style, figure_types={"line"})
    assert styled["outputs"][0]["font_family"] == "Courier New"
    assert styled["outputs"][0]["text_size_pt"] == 11.0
    assert styled["outputs"][0]["width_mm"] == 120.0


def test_apply_to_task_does_not_mutate_the_original():
    task = {"outputs": [{"id": "a", "type": "line", "input": "x"}]}
    apply_to_task(task, FigureStyle(font_family="Times New Roman"), figure_types={"line"})
    assert "font_family" not in task["outputs"][0]


def test_cjk_detection_reads_visible_task_text():
    assert task_needs_cjk({"title": "模拟光谱", "outputs": []})
    assert not task_needs_cjk({"title": "Simulated spectrum", "outputs": []})
    assert task_needs_cjk({"title": "T", "outputs": [{"id": "a", "caption": "图注"}]})


def test_cjk_family_list_matches_the_toolkit():
    assert "Microsoft YaHei" in CJK_FAMILIES
