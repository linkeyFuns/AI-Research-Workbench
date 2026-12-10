"""Versioned JSON Schema export stays in step with the models."""

from __future__ import annotations

import json

from research_workbench.models import OBJECT_MODELS, SCHEMA_VERSION
from research_workbench.schemas import all_schemas, check_schemas, write_schemas


def test_every_object_kind_has_a_schema():
    assert set(all_schemas()) == set(OBJECT_MODELS) | {"task", "workflow"}


def test_schemas_are_versioned_and_identified():
    for kind, schema in all_schemas().items():
        assert schema["title"] == f"{kind}.v{SCHEMA_VERSION}"
        assert schema["$id"].endswith(f"{kind}.v{SCHEMA_VERSION}.json")


def test_schemas_forbid_unknown_properties():
    for schema in all_schemas().values():
        assert schema.get("additionalProperties") is False


def test_write_then_check_reports_no_drift(tmp_path):
    written = write_schemas(tmp_path)
    assert len(written) == len(all_schemas())
    assert check_schemas(tmp_path) == []
    for path in written:
        assert json.loads(path.read_text(encoding="utf-8"))


def test_check_reports_missing_and_outdated_files(tmp_path):
    write_schemas(tmp_path)
    (tmp_path / f"project.v{SCHEMA_VERSION}.json").unlink()
    other = tmp_path / f"run.v{SCHEMA_VERSION}.json"
    other.write_text("{}", encoding="utf-8")
    problems = check_schemas(tmp_path)
    assert any(item.startswith("missing:") for item in problems)
    assert any(item.startswith("outdated:") for item in problems)


def test_repository_schema_files_match_the_models():
    from pathlib import Path

    directory = Path(__file__).resolve().parents[2] / "schemas"
    assert check_schemas(directory) == []
