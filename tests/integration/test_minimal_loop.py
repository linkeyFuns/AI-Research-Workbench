"""End-to-end run of the minimal research loop through the real CLI.

Requires the generation extra (matplotlib, python-pptx). It is skipped, not
passed, when those are missing or when the machine has no CJK font, because the
example task renders Chinese text.
"""

from __future__ import annotations

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from research_workbench.doctor import font_report

REPO_ROOT = Path(__file__).resolve().parents[2]
DEMO = REPO_ROOT / "examples" / "minimal_loop" / "run_demo.py"
SVG_NS = "{http://www.w3.org/2000/svg}"

pytest.importorskip("matplotlib", reason="figure generation is unavailable")
pytest.importorskip("pptx", reason="slide generation is unavailable")

if not font_report().get("cjk_fonts"):
    pytest.skip("no CJK font is installed; the example task renders Chinese text",
                allow_module_level=True)


@pytest.fixture(scope="module")
def demo_run(tmp_path_factory):
    workspace = tmp_path_factory.mktemp("workspace") / "ResearchWorkspace"
    process = subprocess.run(
        [sys.executable, "-X", "utf8", str(DEMO), "--workspace", str(workspace)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=REPO_ROOT,
    )
    assert process.returncode == 0, f"{process.stdout}\n{process.stderr}"
    return workspace, json.loads(process.stdout)


def test_loop_reaches_machine_checked_and_keeps_human_review_pending(demo_run):
    _, summary = demo_run
    assert summary["generation_status"] == "generated"
    assert summary["artifact_state"] == "machine_checked"
    assert summary["machine_check"] == "passed"
    assert summary["missing_for_release"] == ["current human approval"]
    assert summary["raw_data_verified"] is True


def test_evidence_chain_links_dataset_run_and_artifact(demo_run):
    _, summary = demo_run
    assert "ds-simulated-spectrum" in summary["upstream_objects"]
    assert any(item.startswith("run-") for item in summary["upstream_objects"])


def test_figure_is_editable_vector_with_native_text(demo_run):
    workspace, _ = demo_run
    svg_path = next(workspace.glob("artifacts/*/*/outputs/spectrum/figure.svg"))
    root = ET.parse(svg_path).getroot()
    assert len(list(root.iter(f"{SVG_NS}text"))) > 4
    assert len(list(root.iter(f"{SVG_NS}image"))) == 0
    assert svg_path.with_suffix(".pdf").is_file()
    assert svg_path.with_suffix(".png").is_file()


def test_deck_uses_native_editable_objects(demo_run):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    workspace, _ = demo_run
    deck_path = next(workspace.glob("artifacts/*/*/outputs/deck/presentation.pptx"))
    deck = Presentation(deck_path)
    assert len(deck.slides) >= 3
    texts = [shape.text for slide in deck.slides for shape in slide.shapes if shape.has_text_frame]
    assert any("模拟" in text for text in texts)
    pictures = [shape for slide in deck.slides for shape in slide.shapes
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE]
    assert pictures, "the deck should embed the generated figure"


def test_run_log_and_report_are_recorded(demo_run):
    workspace, _ = demo_run
    logs = list(workspace.glob("runs/*.log"))
    assert logs and logs[0].read_text(encoding="utf-8").strip()
    reports = list(workspace.glob("artifacts/*/*/report.json"))
    assert reports and json.loads(reports[0].read_text(encoding="utf-8"))["status"] == "generated"


def test_changing_raw_data_marks_the_artifact_stale(demo_run):
    workspace, _ = demo_run
    raw = workspace / "datasets" / "raw" / "ds-simulated-spectrum" / "simulated_spectrum.csv"
    lines = raw.read_text(encoding="utf-8").splitlines()
    lines[1] = "500.0000,0.0000000000,0.0000000001"
    raw.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    process = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "research_workbench.cli", "invalidate",
         "--workspace", str(workspace), "--actor", "tester", "--json"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=REPO_ROOT,
    )
    assert process.returncode == 1, process.stdout + process.stderr
    report = json.loads(process.stdout)
    assert report["stale_artifacts"] == ["art-simulated-spectrum"]
    assert report["recheck"]


def test_release_is_refused_after_invalidation(demo_run):
    workspace, _ = demo_run
    process = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "research_workbench.cli", "review", "release",
         "art-simulated-spectrum", "--workspace", str(workspace), "--actor", "tester"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=REPO_ROOT,
    )
    assert process.returncode != 0
    assert "approval" in process.stderr
