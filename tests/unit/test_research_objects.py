"""The research objects that close the chain from question to model."""

from __future__ import annotations

import pytest

from research_workbench.errors import ValidationError
from research_workbench.models import OBJECT_MODELS, build


def test_every_required_object_kind_exists():
    required = {"project", "research_question", "hypothesis", "experiment", "sample",
                "instrument", "dataset", "model", "run", "reference", "claim", "artifact",
                "review", "agent_activity"}
    assert required <= set(OBJECT_MODELS)


def test_question_requires_the_question_itself():
    with pytest.raises(ValidationError):
        build("research_question", {"id": "q1", "title": "T", "created_by": "t",
                                     "limitations": []})


def test_hypothesis_must_state_what_would_falsify_it():
    with pytest.raises(ValidationError) as error:
        build("hypothesis", {"id": "h1", "title": "T", "created_by": "t",
                             "limitations": [], "statement": "X causes Y"})
    assert "falsification" in str(error.value)


def test_hypothesis_keeps_predictions_and_assumptions():
    obj = build("hypothesis", {
        "id": "h1", "title": "T", "created_by": "t", "limitations": [],
        "statement": "X causes Y", "falsification": "no Y when X is removed",
        "predictions": ["Y rises with X"], "assumptions": ["no other variable changes"],
    })
    assert obj.predictions == ["Y rises with X"]
    assert obj.assumptions == ["no other variable changes"]


def test_sample_keeps_its_code_across_experiments(registry):
    sample = registry.create("sample", {
        "id": "s1", "title": "硅基片", "created_by": "t", "limitations": [],
        "sample_code": "S-01", "composition": "p-Si (100)", "preparation": "乙醇超声清洗",
    }, "t")
    assert sample.sample_code == "S-01"
    assert registry.get("s1").composition == "p-Si (100)"


def test_sample_requires_a_code():
    with pytest.raises(ValidationError):
        build("sample", {"id": "s1", "title": "T", "created_by": "t", "limitations": []})


def test_instrument_records_its_configuration(registry):
    instrument = registry.create("instrument", {
        "id": "i1", "title": "磁控溅射台", "created_by": "t", "limitations": [],
        "instrument_type": "反应磁控溅射", "manufacturer": "Plasmionique",
        "configuration": {"power": "100 W", "pressure": "1.3 Pa"},
        "calibration": "2026-11-01 校准", "calibration_due": "2027-11-01",
    }, "t")
    assert instrument.configuration["power"] == "100 W"
    assert instrument.calibration_due == "2027-11-01"


def test_model_records_where_it_is_valid(registry):
    model = registry.create("model", {
        "id": "m1", "title": "Voigt 线形", "created_by": "t", "limitations": [],
        "model_type": "谱线展宽", "equations": "Voigt = Gaussian ⊗ Lorentzian",
        "assumptions": ["热展宽与仪器响应可分离"],
        "validity_range": "仅适用于光学薄条件",
    }, "t")
    assert model.validity_range == "仅适用于光学薄条件"
    assert model.assumptions == ["热展宽与仪器响应可分离"]


def test_model_requires_a_type():
    with pytest.raises(ValidationError):
        build("model", {"id": "m1", "title": "T", "created_by": "t", "limitations": []})


def test_agent_activity_records_scope_and_approval(registry):
    activity = registry.create("agent_activity", {
        "id": "aa1", "title": "AI 生成图件", "created_by": "t", "limitations": [],
        "agent": "claude", "action": "生成多面板图", "target_id": "art-1",
        "inputs": ["ds-1"], "outputs": ["figure.svg"],
        "rationale": "按 PSST 规范出图",
        "approved_by": "张三", "approved_at": "2026-12-10",
    }, "t")
    assert activity.agent == "claude"
    assert activity.approved_by == "张三"
    assert activity.requires_human_approval is True


def test_approval_needs_both_person_and_time():
    with pytest.raises(ValidationError):
        build("agent_activity", {"id": "aa1", "title": "T", "created_by": "t",
                                 "limitations": [], "agent": "a", "action": "b",
                                 "approved_by": "张三"})
    with pytest.raises(ValidationError):
        build("agent_activity", {"id": "aa1", "title": "T", "created_by": "t",
                                 "limitations": [], "agent": "a", "action": "b",
                                 "approved_at": "2026-12-10"})


def test_agent_activity_requires_agent_and_action():
    with pytest.raises(ValidationError):
        build("agent_activity", {"id": "aa1", "title": "T", "created_by": "t",
                                 "limitations": [], "agent": "a"})


def test_new_relations_are_accepted(registry):
    registry.create("research_question", {"id": "q1", "title": "Q", "created_by": "t",
                                          "limitations": [], "question": "为什么？"}, "t")
    registry.create("hypothesis", {"id": "h1", "title": "H", "created_by": "t",
                                   "limitations": [], "statement": "因为 X",
                                   "falsification": "若无 X"}, "t")
    registry.create("experiment", {"id": "e1", "title": "E", "created_by": "t",
                                   "limitations": [], "purpose": "验证"}, "t")
    registry.create("sample", {"id": "s1", "title": "S", "created_by": "t",
                               "limitations": [], "sample_code": "S-01"}, "t")
    for src, dst, relation in (("h1", "q1", "addresses"), ("e1", "h1", "tests"),
                               ("e1", "s1", "uses")):
        registry.link(src, dst, relation, "t")
    assert registry.upstream("q1")[0]["relation"] == "addresses"
    assert registry.upstream("h1")[0]["relation"] == "tests"
    assert registry.upstream("s1")[0]["relation"] == "uses"


def test_unknown_fields_are_still_rejected_on_new_objects():
    with pytest.raises(ValidationError):
        build("sample", {"id": "s1", "title": "T", "created_by": "t", "limitations": [],
                         "sample_code": "S-01", "secret_smoothed": True})
