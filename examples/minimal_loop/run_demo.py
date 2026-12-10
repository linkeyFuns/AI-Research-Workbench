#!/usr/bin/env python3
"""Run the minimal research loop end to end through the real ``rwb`` CLI.

Creates a private workspace, registers a project, an experiment and a dataset,
generates an editable figure and slide deck from clearly simulated data, runs
the machine check, and leaves the human review pending on purpose.

Usage:
    python examples/minimal_loop/run_demo.py --workspace D:\\ResearchWorkspace
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_DIR = Path(__file__).resolve().parent
SOURCE_CSV = EXAMPLE_DIR / "data" / "simulated_spectrum.csv"

PROJECT_ID = "demo-minimal-loop"
EXPERIMENT_ID = "exp-simulated-spectrum"
DATASET_ID = "ds-simulated-spectrum"
ARTIFACT_ID = "art-simulated-spectrum"

TASK = {
    "schema_version": 1,
    "title": "最小科研闭环：模拟光谱分量对照",
    "authors": "AI Research Workbench 示例",
    "purpose": "最小端到端闭环验证",
    "audience": "工作站维护者",
    "language": "zh-CN",
    "theme": "auto",
    "inputs": [
        {
            "id": "spectrum",
            "path": f"../../datasets/raw/{DATASET_ID}/simulated_spectrum.csv",
            "source_kind": "simulation",
            "source_reference": "examples/minimal_loop/data/make_simulated_spectrum.py 生成的解析式模拟数据",
        }
    ],
    "outputs": [
        {
            "id": "spectrum",
            "type": "multipanel",
            "input": "spectrum",
            "x_label": "波长",
            "x_unit": "nm",
            "y_label": "模拟强度",
            "y_unit": "1",
            "titles": ["模拟分量 A", "模拟分量 B"],
            "caption": "两个模拟分量共享同一波长轴；数值由解析式生成，不代表任何实测光谱。",
        },
        {
            "id": "deck",
            "type": "ppt",
            "slides": [
                {
                    "title": "数据来源",
                    "layout": "summary",
                    "bullets": [
                        "全部数值为模拟数据，由 make_simulated_spectrum.py 生成。",
                        "不对应任何真实仪器、放电条件或实验结果。",
                    ],
                },
                {
                    "title": "模拟分量对照",
                    "layout": "figure_text",
                    "key_result": "两个模拟分量可在同一波长轴上比较。",
                    "bullets": ["分量 A 中心 505.0 nm", "分量 B 中心 511.0 nm"],
                    "figures": ["spectrum"],
                },
            ],
        },
    ],
}


def rwb(workspace: Path, *args: str, actor: str = "demo-runner", expect: int = 0) -> Any:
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

    rwb(workspace, "init", str(workspace), "--id", "demo-workspace")
    rwb(workspace, "project", "create", "--id", PROJECT_ID,
        "--title", "最小科研闭环示例",
        "--question", "模拟分量在同一波长轴上的形状差异如何呈现？",
        "--limitation", "示例数据为解析式模拟，不构成实验结论。")
    rwb(workspace, "experiment", "create", "--id", EXPERIMENT_ID, "--project", PROJECT_ID,
        "--title", "模拟光谱分量生成", "--purpose", "为闭环演练生成可复现的模拟输入",
        "--limitation", "无真实实验，仅演练登记流程。")
    rwb(workspace, "dataset", "import", "--id", DATASET_ID, "--project", PROJECT_ID,
        "--experiment", EXPERIMENT_ID, "--title", "模拟光谱分量",
        "--file", str(SOURCE_CSV), "--role", "raw",
        "--source-kind", "simulation",
        "--source-reference", "examples/minimal_loop/data/make_simulated_spectrum.py",
        "--unit", "wavelength_nm=nm", "--unit", "intensity=1",
        "--limitation", "模拟数据，不得作为实验证据。")

    task_dir = workspace / "workflows" / "minimal_loop"
    task_dir.mkdir(parents=True, exist_ok=True)
    task_path = task_dir / "task.json"
    task_path.write_text(json.dumps(TASK, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8", newline="\n")

    generated = rwb(workspace, "artifact", "generate",
                    "--task", str(task_path), "--project", PROJECT_ID,
                    "--id", ARTIFACT_ID, "--title", "模拟光谱分量图与汇报",
                    "--type", "figure-and-deck", "--dataset", DATASET_ID,
                    "--standard", "workbench-general-profile",
                    "--toolkit", args.toolkit,
                    "--caption", "模拟数据生成的图件与汇报页。")
    check = rwb(workspace, "review", "check", ARTIFACT_ID)
    trace = rwb(workspace, "trace", ARTIFACT_ID)
    verify = rwb(workspace, "dataset", "verify", DATASET_ID)

    summary = {
        "workspace": str(workspace),
        "artifact_state": generated["artifact_state"],
        "generation_status": generated["generation_status"],
        "machine_check": generated["machine_check"]["result"],
        "registered_files": len(generated["registered_files"]),
        "missing_for_release": check["missing_for_release"],
        "upstream_objects": [item["id"] for item in trace["upstream"]],
        "raw_data_verified": verify["verified"],
        "open_items": generated["open_items"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if generated["exit_code"] != 0 or not verify["verified"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
