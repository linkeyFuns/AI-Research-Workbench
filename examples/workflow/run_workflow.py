#!/usr/bin/env python3
"""Run the two-node workflow example end to end through the real ``rwb`` CLI.

Node ``figure`` renders an editable SVG from registered simulated data. Node
``deck`` consumes that SVG as an asset and builds a slide deck around it, so
the run exercises real data flow between nodes rather than two independent
tasks.

Usage:
    python examples/workflow/run_workflow.py --workspace D:\\ResearchWorkspace\\wf
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_DIR = Path(__file__).resolve().parent
SOURCE_CSV = REPO_ROOT / "examples" / "minimal_loop" / "data" / "simulated_spectrum.csv"

PROJECT_ID = "demo-workflow"
DATASET_ID = "ds-simulated-spectrum"


def rwb(workspace: Path, *args: str, actor: str = "workflow-runner", expect: int = 0) -> Any:
    command = [sys.executable, "-X", "utf8", "-m", "research_workbench.cli", *args,
               "--workspace", str(workspace), "--actor", actor, "--json"]
    process = subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", cwd=REPO_ROOT)
    if process.returncode != expect:
        raise SystemExit(
            f"command failed ({process.returncode}, expected {expect}): {' '.join(args)}\n"
            f"stdout: {process.stdout}\nstderr: {process.stderr}"
        )
    return json.loads(process.stdout) if process.stdout.strip() else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--toolkit", default=str(REPO_ROOT))
    args = parser.parse_args()
    workspace = args.workspace.expanduser().resolve()
    if workspace.exists():
        raise SystemExit(f"Refusing to reuse an existing directory: {workspace}")
    workspace.mkdir(parents=True)

    rwb(workspace, "init", str(workspace), "--id", "workflow-workspace")
    rwb(workspace, "project", "create", "--id", PROJECT_ID, "--title", "工作流端到端示例",
        "--limitation", "示例数据为解析式模拟，不构成实验结论。")
    rwb(workspace, "dataset", "import", "--id", DATASET_ID, "--project", PROJECT_ID,
        "--title", "模拟光谱分量", "--file", str(SOURCE_CSV), "--role", "raw",
        "--source-kind", "simulation",
        "--source-reference", "examples/minimal_loop/data/make_simulated_spectrum.py",
        "--unit", "wavelength_nm=nm", "--unit", "intensity=1",
        "--limitation", "模拟数据，不得作为实验证据。")

    workflows = workspace / "workflows"
    workflows.mkdir(parents=True, exist_ok=True)
    for name in ("figure_task.json", "deck_task.json", "workflow.yaml"):
        shutil.copyfile(EXAMPLE_DIR / name, workflows / name)

    validated = rwb(workspace, "workflow", "validate", str(workflows / "workflow.yaml"))
    report = rwb(workspace, "workflow", "run", str(workflows / "workflow.yaml"),
                 "--toolkit", args.toolkit, "--code-revision", "example")
    status = rwb(workspace, "workflow", "status", report["run_id"])

    summary = {
        "workspace": str(workspace),
        "order": validated["order"],
        "workflow_status": report["status"],
        "nodes": {item["node"]: item["status"] for item in report["nodes"]},
        "outputs": {item["node"]: item["outputs"] for item in report["nodes"]},
        "recorded_nodes": len(status["nodes"]),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "succeeded" else 1


if __name__ == "__main__":
    raise SystemExit(main())
