"""Machine-checkable figure compliance against a standard's stated limits."""

from __future__ import annotations

from pathlib import Path

import pytest

from research_workbench.compliance import check_artifact
from research_workbench.errors import ValidationError
from research_workbench.standards import FigureConstraint, StandardRecord, find, load_registry

REPO_ROOT = Path(__file__).resolve().parents[2]

SVG_TEMPLATE = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="60mm" '
    'viewBox="0 0 200 60">'
    '<text x="10" y="20" font-size="{size}" font-family="{family}">Label</text>'
    "</svg>"
)


def make_standard(**figure) -> StandardRecord:
    return StandardRecord(
        id="test-standard", source_file="memory", name="Test", publisher="Test",
        scope="test", verified_date="2026-12-10", official_url="https://example.org",
        source_location="Figures", figure=FigureConstraint(**figure),
    )


def make_artifact(registry, workspace, artifact_id="art-1", svg: str | None = None,
                  with_png: bool = False):
    artifact = registry.create("artifact", {
        "id": artifact_id, "title": "Figure", "artifact_type": "figure",
        "created_by": "tester", "limitations": [],
    }, "tester")
    items = []
    if svg is not None:
        path = workspace.directory("artifacts") / f"{artifact_id}.svg"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(svg, encoding="utf-8", newline="\n")
        items.append((workspace.relative(path), "output"))
    if with_png:
        from PIL import Image

        png = workspace.directory("artifacts") / f"{artifact_id}.png"
        Image.new("RGB", (1772, 1000), "white").save(png)
        items.append((workspace.relative(png), "output"))
    if items:
        registry.register_files(artifact_id, items, "tester")
    return artifact


def statuses(report) -> dict[str, str]:
    return {item["rule"]: item["status"] for item in report["findings"]}


def test_width_matching_a_stated_typical_width_passes(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="85mm", size="9pt", family="Times"))
    report = check_artifact(registry, artifact.id, make_standard(single_column_width_mm=85))
    assert statuses(report)["figure_width"] == "pass"


def test_width_outside_the_stated_widths_is_a_finding(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="120mm", size="9pt", family="Times"))
    report = check_artifact(registry, artifact.id, make_standard(single_column_width_mm=85))
    assert statuses(report)["figure_width"] == "finding"


def test_text_size_outside_the_range_is_a_finding(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="85mm", size="5pt", family="Times"))
    report = check_artifact(registry, artifact.id,
                            make_standard(single_column_width_mm=85, text_size_pt=(8.0, 12.0)))
    assert statuses(report)["text_size"] == "finding"


def test_text_size_inside_the_range_passes(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="85mm", size="9pt", family="Times"))
    report = check_artifact(registry, artifact.id,
                            make_standard(single_column_width_mm=85, text_size_pt=(8.0, 12.0)))
    assert statuses(report)["text_size"] == "pass"


def test_font_family_outside_the_stated_set_is_a_finding(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="85mm", size="9pt", family="DejaVu Sans"))
    report = check_artifact(registry, artifact.id,
                            make_standard(single_column_width_mm=85,
                                          vector_font_families=["Times", "Helvetica"]))
    assert statuses(report)["font_family"] == "finding"


def test_font_family_inside_the_stated_set_passes(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="85mm", size="9pt", family="Times"))
    report = check_artifact(registry, artifact.id,
                            make_standard(single_column_width_mm=85,
                                          vector_font_families=["Times", "Helvetica"]))
    assert statuses(report)["font_family"] == "pass"


def test_missing_preferred_vector_format_is_a_finding(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="85mm", size="9pt", family="Times"))
    report = check_artifact(registry, artifact.id,
                            make_standard(preferred_vector_formats=["EPS", "PDF"]))
    assert statuses(report)["vector_format"] == "finding"


def test_resolution_below_the_stated_figure_is_a_finding(registry, workspace):
    artifact = make_artifact(registry, workspace,
                             svg=SVG_TEMPLATE.format(width="85mm", size="9pt", family="Times"),
                             with_png=True)
    report = check_artifact(registry, artifact.id,
                            make_standard(single_column_width_mm=85,
                                          raster_resolution_dpi=1200))
    assert statuses(report)["raster_resolution"] == "finding"


def test_rules_a_standard_does_not_state_are_not_checkable(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="85mm", size="9pt", family="Times"))
    report = check_artifact(registry, artifact.id, make_standard(single_column_width_mm=85))
    result = statuses(report)
    assert result["text_size"] == "not_checkable"
    assert result["raster_resolution"] == "not_checkable"


def test_standard_without_figure_rules_reports_nothing_checkable(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="85mm", size="9pt", family="Times"))
    record = StandardRecord(id="plain", source_file="memory", name="Plain", publisher="P",
                            scope="s", verified_date="2026-12-10",
                            official_url="https://example.org", source_location="Figures")
    report = check_artifact(registry, artifact.id, record)
    assert report["findings"][0]["status"] == "not_checkable"


def test_manual_checks_are_always_returned(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="85mm", size="9pt", family="Times"))
    report = check_artifact(registry, artifact.id, make_standard(single_column_width_mm=85))
    assert report["manual_checks"]
    assert "not a scientific" in report["scope"]


def test_non_artifact_target_is_rejected(registry):
    project = registry.create("project", {"id": "p1", "title": "P", "created_by": "t",
                                          "limitations": []}, "t")
    with pytest.raises(ValidationError):
        check_artifact(registry, project.id, make_standard(single_column_width_mm=85))


def test_repository_standard_can_be_used_directly(registry, workspace):
    artifact = make_artifact(registry, workspace, svg=SVG_TEMPLATE.format(
        width="85mm", size="9pt", family="Times"))
    record = find(load_registry(REPO_ROOT), "psst_author_guidelines")
    report = check_artifact(registry, artifact.id, record)
    assert report["standard"] == "psst_author_guidelines"
    assert report["anchor"]
    assert {item["requirement_level"] for item in report["findings"]} == {"guidance"}
