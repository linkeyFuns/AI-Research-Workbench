"""Knowledge notes must render registered objects, never invented prose."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from research_workbench.errors import ValidationError
from research_workbench.knowledge import (default_week, experiment_report, literature_card,
                                          weekly_report, write_note)


def make_reference(registry, **overrides):
    payload = {"id": "ref-1", "title": "Zhang et al. 2022", "created_by": "tester",
               "doi": "10.3390/ma15217849", "limitations": []}
    payload.update(overrides)
    return registry.create("reference", payload, "tester")


def test_card_records_the_exact_reading_position(registry):
    make_reference(registry, read_status="verified", read_by="张三", read_at="2026-12-10",
                   locator="Table 1", evidence_kind="quote", excerpt="基片温度 350–600 °C")
    card = literature_card(registry, "ref-1")
    assert "Table 1" in card
    assert "张三" in card
    assert "verified" in card
    assert "基片温度 350–600 °C" in card
    assert "未核验" not in card


def test_unverified_reference_is_marked_as_such(registry):
    make_reference(registry)
    card = literature_card(registry, "ref-1")
    assert "未核验" in card
    assert "不构成对该文献支持任何论断的确认" in card


def test_card_links_the_claims_it_supports_and_contradicts(registry):
    make_reference(registry, read_status="read", locator="p.3")
    registry.create("claim", {"id": "cl-1", "title": "论断", "created_by": "t",
                              "statement": "温度影响相组成", "limitations": []}, "t")
    registry.create("claim", {"id": "cl-2", "title": "反论断", "created_by": "t",
                              "statement": "压力不影响相组成", "limitations": []}, "t")
    registry.link("ref-1", "cl-1", "supports", "t")
    registry.link("ref-1", "cl-2", "contradicts", "t")
    card = literature_card(registry, "ref-1")
    assert "支持 [[cl-1]]" in card
    assert "反对 [[cl-2]]" in card
    assert "温度影响相组成" in card


def test_card_carries_object_identity_and_limitations(registry):
    make_reference(registry, limitations=["仅覆盖论文报告的六个温度点"])
    card = literature_card(registry, "ref-1")
    assert "object_id: ref-1" in card
    assert "content_hash:" in card
    assert "仅覆盖论文报告的六个温度点" in card


def test_card_rejects_a_non_reference(registry):
    registry.create("project", {"id": "p1", "title": "P", "created_by": "t", "limitations": []}, "t")
    with pytest.raises(ValidationError):
        literature_card(registry, "p1")


def test_experiment_report_lists_registered_fields_and_relations(registry):
    registry.create("experiment", {
        "id": "exp-1", "title": "溅射实验", "created_by": "t",
        "purpose": "验证工艺", "performed_on": "2026-12-01", "operator": "李四",
        "instrument": "磁控溅射台", "sample_ids": ["S-01"],
        "procedure": ["清洗基片", "抽真空"], "parameters": {"Ar": "100 sccm"},
        "anomalies": ["第 3 次放电异常"], "limitations": ["未记录靶基距"],
    }, "t")
    registry.create("dataset", {"id": "ds-1", "title": "数据", "created_by": "t",
                                "limitations": []}, "t")
    registry.link("exp-1", "ds-1", "derived_from", "t")
    report = experiment_report(registry, "exp-1")
    assert "验证工艺" in report
    assert "李四" in report
    assert "S-01" in report
    assert "清洗基片" in report
    assert "Ar: 100 sccm" in report
    assert "第 3 次放电异常" in report
    assert "未记录靶基距" in report
    assert "[[ds-1]]" in report


def test_experiment_report_rejects_a_non_experiment(registry):
    registry.create("project", {"id": "p1", "title": "P", "created_by": "t", "limitations": []}, "t")
    with pytest.raises(ValidationError):
        experiment_report(registry, "p1")


def test_weekly_report_lists_only_recorded_changes(registry):
    registry.create("project", {"id": "p1", "title": "P", "created_by": "t", "limitations": []}, "t")
    registry.create("artifact", {"id": "art-1", "project_id": "p1", "title": "图件",
                                 "artifact_type": "figure", "created_by": "t",
                                 "limitations": ["模拟数据"]}, "t")
    since, until = default_week(date(2026, 12, 10))
    report = weekly_report(registry, "p1", since, until)
    assert "科研周报" in report
    assert "art-1" in report
    assert "模拟数据" in report


def test_weekly_report_is_empty_when_nothing_was_recorded(registry):
    registry.create("project", {"id": "p1", "title": "P", "created_by": "t", "limitations": []}, "t")
    since = date(2000, 1, 1)
    report = weekly_report(registry, "p1", since, since + timedelta(days=6))
    assert "本期没有登记任何变动" in report


def test_weekly_report_includes_claim_state(registry):
    registry.create("project", {"id": "p1", "title": "P", "created_by": "t", "limitations": []}, "t")
    registry.create("claim", {"id": "cl-1", "project_id": "p1", "title": "论断",
                              "created_by": "t", "statement": "X 导致 Y", "limitations": []}, "t")
    since, until = default_week(date(2026, 12, 10))
    report = weekly_report(registry, "p1", since, until)
    assert "X 导致 Y" in report
    assert "proposed" in report


def test_notes_are_written_into_the_workspace_knowledge_directory(workspace, registry):
    make_reference(registry)
    path = write_note(workspace, "card-ref-1", literature_card(registry, "ref-1"))
    assert path.parent == workspace.directory("knowledge")
    assert path.name == "card-ref-1.md"
    assert path.read_text(encoding="utf-8").startswith("---")


def test_default_week_is_the_last_seven_days():
    since, until = default_week(date(2026, 12, 10))
    assert until == date(2026, 12, 10)
    assert since == date(2026, 12, 4)
