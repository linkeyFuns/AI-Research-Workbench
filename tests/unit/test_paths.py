"""Path confinement and symlink escape checks."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from research_workbench.errors import SafetyError
from research_workbench.paths import is_symlink_escape, relative_posix, resolve_within


@pytest.mark.parametrize("relative", [
    "../outside.txt", "..\\outside.txt", "/etc/passwd", "C:\\Windows\\system32",
    "sub/../../escape", "",
])
def test_unsafe_relative_paths_are_rejected(workspace, relative):
    with pytest.raises(SafetyError):
        resolve_within(workspace.root, relative)


def test_absolute_path_outside_root_is_rejected(workspace, tmp_path):
    outside = tmp_path / "outside.txt"
    outside.write_text("x", encoding="utf-8")
    with pytest.raises(SafetyError):
        resolve_within(workspace.root, outside)


def test_path_inside_root_resolves(workspace):
    target = workspace.directory("datasets_raw") / "a.csv"
    target.write_text("x", encoding="utf-8")
    assert resolve_within(workspace.root, "datasets/raw/a.csv") == target.resolve()
    assert relative_posix(workspace.root, target) == "datasets/raw/a.csv"


def test_symlink_escape_is_detected(workspace, tmp_path):
    outside = tmp_path / "secret.txt"
    outside.write_text("secret", encoding="utf-8")
    link = workspace.directory("references") / "link.txt"
    try:
        os.symlink(outside, link)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is unavailable in this environment")
    assert is_symlink_escape(workspace.root, link)
    with pytest.raises(SafetyError):
        resolve_within(workspace.root, "references/link.txt")
