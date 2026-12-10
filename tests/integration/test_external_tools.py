"""External tool adapters against the real CLIs.

Skipped unless ``RWB_SPECTRA_CLI`` and ``RWB_ARSPEC_CLI`` point at working
executables, because the two repositories live in their own environments and
are not installed by this project's dependencies.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from research_workbench.external_tools import detect_arspec_version, verify_external_tool

REPO_ROOT = Path(__file__).resolve().parents[2]
DEMO = REPO_ROOT / "examples" / "external_tools" / "run_external.py"

SPECTRA_CLI = os.environ.get("RWB_SPECTRA_CLI")
ARSPEC_CLI = os.environ.get("RWB_ARSPEC_CLI")
SAMPLE = Path(os.environ.get("RWB_SPECTRA_SAMPLE",
                             "D:/Dev/Projects/spectra-platform/poc/_p2/in/ext_two_col.csv"))

if not SPECTRA_CLI or not ARSPEC_CLI or not SAMPLE.is_file():
    pytest.skip("external CLIs or the sample spectrum are not configured",
                allow_module_level=True)
if not verify_external_tool(SPECTRA_CLI) or not verify_external_tool(ARSPEC_CLI):
    pytest.skip("a configured external CLI does not run", allow_module_level=True)


@pytest.fixture(scope="module")
def external_run(tmp_path_factory):
    workspace = tmp_path_factory.mktemp("external") / "ResearchWorkspace"
    process = subprocess.run(
        [sys.executable, "-X", "utf8", str(DEMO), "--workspace", str(workspace),
         "--spectra-cli", SPECTRA_CLI, "--spectra-version", "verified",
         "--arspec-cli", ARSPEC_CLI, "--sample", str(SAMPLE)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=REPO_ROOT,
    )
    assert process.returncode == 0, f"{process.stdout}\n{process.stderr}"
    return workspace, json.loads(process.stdout)


def test_both_external_nodes_succeed(external_run):
    _, summary = external_run
    assert summary["workflow_status"] == "succeeded"
    assert summary["nodes"] == {"spectra": "succeeded", "arspec": "succeeded"}


def test_spectra_report_is_produced(external_run):
    workspace, summary = external_run
    report = workspace / summary["outputs"]["spectra"]["report"]
    assert report.is_file()
    assert report.read_text(encoding="utf-8").strip()


def test_arspec_receipt_records_a_synthetic_run(external_run):
    workspace, summary = external_run
    receipt = json.loads((workspace / summary["outputs"]["arspec"]["receipt"]).read_text(encoding="utf-8"))
    assert receipt


def test_arspec_version_is_detected_from_the_cli():
    version = detect_arspec_version(ARSPEC_CLI)
    assert version.lower().startswith("arspectwin")
