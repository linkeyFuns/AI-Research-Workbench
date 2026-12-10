"""Shared fixtures.

The new package and the legacy ``04_Toolkit`` scripts both use the name
``research_workbench``. These tests deliberately keep ``04_Toolkit`` off
``sys.path`` so the installed package is the one under test.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from research_workbench.config import default_config, load_workspace, write_config
from research_workbench.db import Database
from research_workbench.gate import Gate
from research_workbench.registry import Registry

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLKIT = REPO_ROOT / "04_Toolkit"


@pytest.fixture(autouse=True)
def _isolate_toolkit_namespace():
    removed = [entry for entry in sys.path if Path(entry).resolve() == TOOLKIT.resolve()]
    for entry in removed:
        sys.path.remove(entry)
    yield


@pytest.fixture
def workspace(tmp_path: Path):
    root = tmp_path / "workspace"
    root.mkdir()
    config_path = root / "workspace.yaml"
    write_config(config_path, default_config("test-workspace"))
    space = load_workspace(config_path)
    space.create_directories()
    return space


@pytest.fixture
def database(workspace):
    with Database(workspace.database_path) as db:
        yield db


@pytest.fixture
def registry(workspace, database):
    return Registry(workspace, database)


@pytest.fixture
def gate(registry):
    return Gate(registry)


@pytest.fixture
def project(registry):
    return registry.create("project", {
        "id": "proj-1", "title": "Test project", "created_by": "tester", "limitations": [],
    }, "tester")
