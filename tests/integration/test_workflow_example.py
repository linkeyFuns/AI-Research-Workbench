"""End-to-end run of the two-node workflow example through the real CLI.

Skipped, not passed, when generation dependencies or a CJK font are missing.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from research_workbench.doctor import font_report
from research_workbench.generation import find_toolkit, probe_inkscape, verify_tool

REPO_ROOT = Path(__file__).resolve().parents[2]
DEMO = REPO_ROOT / "examples" / "workflow" / "run_workflow.py"

pytest.importorskip("matplotlib", reason="figure generation is unavailable")
pytest.importorskip("pptx", reason="slide generation is unavailable")

if not font_report().get("cjk_fonts"):
    pytest.skip("no CJK font is installed; the example task renders Chinese text",
                allow_module_level=True)

# The downstream node re-exports an upstream SVG as an asset, which needs Inkscape.
_inkscape = probe_inkscape(find_toolkit(REPO_ROOT))
if not _inkscape or not verify_tool("inkscape", _inkscape):
    pytest.skip("Inkscape CLI is required to export the asset produced upstream",
                allow_module_level=True)


def run_cli(workspace: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "research_workbench.cli", *args,
         "--workspace", str(workspace), "--actor", "tester", "--json"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=REPO_ROOT,
    )


@pytest.fixture(scope="module")
def workflow_run(tmp_path_factory):
    workspace = tmp_path_factory.mktemp("workflow") / "ResearchWorkspace"
    process = subprocess.run(
        [sys.executable, "-X", "utf8", str(DEMO), "--workspace", str(workspace)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=REPO_ROOT,
    )
    assert process.returncode == 0, f"{process.stdout}\n{process.stderr}"
    return workspace, json.loads(process.stdout)


def test_nodes_run_in_dependency_order_and_both_succeed(workflow_run):
    _, summary = workflow_run
    assert summary["order"] == ["figure", "deck"]
    assert summary["workflow_status"] == "succeeded"
    assert summary["nodes"] == {"figure": "succeeded", "deck": "succeeded"}


def test_downstream_node_consumes_the_upstream_output(workflow_run):
    workspace, summary = workflow_run
    figure = workspace / summary["outputs"]["figure"]["figure"]
    panel = workspace / summary["outputs"]["deck"]["panel"]
    assert figure.is_file() and panel.is_file()
    assert figure.read_bytes() == panel.read_bytes()


def test_deck_embeds_the_upstream_figure(workflow_run):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    workspace, summary = workflow_run
    deck = Presentation(workspace / summary["outputs"]["deck"]["deck"])
    assert len(deck.slides) >= 3
    pictures = [shape for slide in deck.slides for shape in slide.shapes
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE]
    assert pictures, "the deck should embed the figure produced upstream"


def test_second_run_with_the_same_code_revision_reuses_the_cache(workflow_run):
    workspace, _ = workflow_run
    process = run_cli(workspace, "workflow", "run", str(workspace / "workflows" / "workflow.yaml"),
                      "--code-revision", "example")
    assert process.returncode == 0, process.stdout + process.stderr
    report = json.loads(process.stdout)
    assert {item["node"]: item["status"] for item in report["nodes"]} == {
        "figure": "cached", "deck": "cached"}


def test_changed_code_revision_forces_a_rerun(workflow_run):
    workspace, _ = workflow_run
    process = run_cli(workspace, "workflow", "run", str(workspace / "workflows" / "workflow.yaml"),
                      "--code-revision", "different")
    assert process.returncode == 0, process.stdout + process.stderr
    report = json.loads(process.stdout)
    assert {item["node"]: item["status"] for item in report["nodes"]} == {
        "figure": "succeeded", "deck": "succeeded"}


def test_changing_the_registered_data_invalidates_the_cache(workflow_run):
    workspace, _ = workflow_run
    raw = workspace / "datasets" / "raw" / "ds-simulated-spectrum" / "simulated_spectrum.csv"
    lines = raw.read_text(encoding="utf-8").splitlines()
    lines[1] = "500.0000,0.0000000000,0.0000000001"
    raw.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    process = run_cli(workspace, "workflow", "run", str(workspace / "workflows" / "workflow.yaml"),
                      "--code-revision", "example")
    assert process.returncode == 0, process.stdout + process.stderr
    report = json.loads(process.stdout)
    assert {item["node"]: item["status"] for item in report["nodes"]} == {
        "figure": "succeeded", "deck": "succeeded"}
