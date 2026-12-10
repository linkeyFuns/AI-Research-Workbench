"""Task-file contract: existing tasks stay valid, silent drops are rejected."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from research_workbench.errors import ValidationError
from research_workbench.task_schema import TASK_SCHEMA_VERSION, task_json_schema, validate_task

EXAMPLES = Path(__file__).resolve().parents[2] / "04_Toolkit" / "workbench_examples"


def load(name: str) -> dict:
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", ["plasma.json", "materials.json"])
def test_existing_example_tasks_stay_valid(name):
    task = validate_task(load(name))
    assert task.schema_version == 1
    assert task.outputs


def test_unknown_output_field_is_rejected():
    payload = load("plasma.json")
    payload["outputs"][0]["secret_smoothing"] = "moving average"
    with pytest.raises(ValidationError) as error:
        validate_task(payload)
    assert "secret_smoothing" in str(error.value)


def test_unknown_root_field_is_rejected():
    payload = load("plasma.json")
    payload["instrument_serial"] = "SN-12345"
    with pytest.raises(ValidationError):
        validate_task(payload)


def test_unknown_slide_field_is_rejected():
    payload = load("plasma.json")
    deck = next(item for item in payload["outputs"] if item["type"] == "ppt")
    deck["slides"][0]["speaker_claim"] = "unsupported"
    with pytest.raises(ValidationError):
        validate_task(payload)


def test_art_cannot_be_supplied_because_it_is_overwritten():
    payload = load("plasma.json")
    deck = next(item for item in payload["outputs"] if item["type"] == "ppt")
    deck["slides"][0]["art"] = []
    with pytest.raises(ValidationError):
        validate_task(payload)


def test_axis_fields_for_the_wrong_chart_are_rejected():
    payload = load("materials.json")
    histogram = next(item for item in payload["outputs"] if item["id"] == "counts")
    histogram["x_label"] = "should not be used by a histogram"
    with pytest.raises(ValidationError):
        validate_task(payload)


def test_output_referring_to_unknown_input_is_rejected():
    payload = load("plasma.json")
    payload["outputs"][0]["input"] = "ghost"
    with pytest.raises(ValidationError):
        validate_task(payload)


def test_duplicate_ids_are_rejected():
    payload = load("plasma.json")
    payload["outputs"][1]["id"] = payload["outputs"][0]["id"]
    with pytest.raises(ValidationError):
        validate_task(payload)


def test_unknown_layout_and_theme_are_rejected():
    payload = load("plasma.json")
    payload["theme"] = "neon"
    with pytest.raises(ValidationError):
        validate_task(payload)
    payload = load("plasma.json")
    deck = next(item for item in payload["outputs"] if item["type"] == "ppt")
    deck["slides"][0]["layout"] = "hologram"
    with pytest.raises(ValidationError):
        validate_task(payload)


def test_diagram_edges_must_reference_existing_nodes():
    payload = load("plasma.json")
    flow = next(item for item in payload["outputs"] if item["type"] == "flow")
    flow["edges"].append({"from": "input", "to": "ghost"})
    with pytest.raises(ValidationError):
        validate_task(payload)


def test_ragged_table_is_rejected():
    payload = load("materials.json")
    deck = next(item for item in payload["outputs"] if item["type"] == "ppt")
    deck["slides"][0]["table"].append(["only", "two"])
    with pytest.raises(ValidationError):
        validate_task(payload)


def test_schema_version_must_be_one():
    payload = load("plasma.json")
    payload["schema_version"] = 2
    with pytest.raises(ValidationError):
        validate_task(payload)


def test_task_schema_is_versioned():
    schema = task_json_schema()
    assert schema["title"] == f"task.v{TASK_SCHEMA_VERSION}"
    assert schema["$id"].endswith(f"task.v{TASK_SCHEMA_VERSION}.json")
