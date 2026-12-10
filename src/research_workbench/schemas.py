"""Versioned JSON Schema export for the research object contracts.

Validation itself runs through the Pydantic models, which reject unknown
fields. The exported schemas exist so other tools and agents can read the same
contract without importing Python.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import OBJECT_MODELS, SCHEMA_VERSION
from .task_schema import TASK_SCHEMA_VERSION, task_json_schema
from .workflow import WORKFLOW_SCHEMA_VERSION, workflow_json_schema


def schema_for(kind: str) -> dict[str, Any]:
    if kind == "task":
        return task_json_schema()
    if kind == "workflow":
        return workflow_json_schema()
    model = OBJECT_MODELS[kind]
    schema = model.model_json_schema(mode="serialization")
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["$id"] = f"https://github.com/linkeyFuns/AI-Research-Workbench/schemas/{kind}.v{SCHEMA_VERSION}.json"
    schema["title"] = f"{kind}.v{SCHEMA_VERSION}"
    return schema


def all_schemas() -> dict[str, dict[str, Any]]:
    kinds = sorted(OBJECT_MODELS) + ["task", "workflow"]
    return {kind: schema_for(kind) for kind in kinds}


def _file_name(kind: str) -> str:
    version = {"task": TASK_SCHEMA_VERSION, "workflow": WORKFLOW_SCHEMA_VERSION}.get(kind, SCHEMA_VERSION)
    return f"{kind}.v{version}.json"


def write_schemas(directory: Path) -> list[Path]:
    directory.mkdir(parents=True, exist_ok=True)
    written = []
    for kind, schema in all_schemas().items():
        path = directory / _file_name(kind)
        path.write_text(json.dumps(schema, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                        encoding="utf-8", newline="\n")
        written.append(path)
    return written


def check_schemas(directory: Path) -> list[str]:
    """Report schema files that no longer match the models."""
    problems = []
    for kind, schema in all_schemas().items():
        path = directory / _file_name(kind)
        if not path.is_file():
            problems.append(f"missing: {path.name}")
            continue
        current = json.loads(path.read_text(encoding="utf-8"))
        if current != schema:
            problems.append(f"outdated: {path.name}")
    return problems
