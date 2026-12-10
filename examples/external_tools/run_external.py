#!/usr/bin/env python3
"""Run the external-tool workflow against the two verified research CLIs.

Both interfaces were executed before the adapters were written:

- ``spectra run --out DIR --recipe NAME --json MANIFEST PATHS...``
- ``arspec run synthetic SPEC.json``

The CLIs live in their own environments, so their paths are passed explicitly.
Nothing here claims a scientific result; the ArSpecTwin run is explicitly
synthetic and spectra states that it does not judge physical correctness.

Usage:
    python examples/external_tools/run_external.py --workspace D:\\ResearchWorkspace\\ext `
        --spectra-cli D:\\Dev\\tmp\\venv-spectra\\Scripts\\spectra.exe `
        --arspec-cli D:\\Dev\\tmp\\venv-arspec\\Scripts\\arspec.exe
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
SPECTRA_SAMPLE = Path("D:/Dev/Projects/spectra-platform/poc/_p2/in/ext_two_col.csv")

PROJECT_ID = "demo-external-tools"
DATASET_ID = "ds-spectra-sample"


def rwb(workspace: Path, *args: str, actor: str = "external-runner", expect: int = 0) -> Any:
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
    parser.add_argument("--spectra-cli", required=True)
    parser.add_argument("--spectra-version", default="unknown")
    parser.add_argument("--arspec-cli", required=True)
    parser.add_argument("--sample", type=Path, default=SPECTRA_SAMPLE)
    args = parser.parse_args()

    workspace = args.workspace.expanduser().resolve()
    if workspace.exists():
        raise SystemExit(f"Refusing to reuse an existing directory: {workspace}")
    workspace.mkdir(parents=True)
    if not args.sample.is_file():
        raise SystemExit(f"Sample spectrum not found: {args.sample}")

    rwb(workspace, "init", str(workspace), "--id", "external-workspace")
    rwb(workspace, "project", "create", "--id", PROJECT_ID, "--title", "外部科研软件适配示例",
        "--limitation", "示例数据来自 spectra-platform 的 poc 目录；ArSpecTwin 运行明确为合成数据。")
    rwb(workspace, "dataset", "import", "--id", DATASET_ID, "--project", PROJECT_ID,
        "--title", "spectra 样例光谱", "--file", str(args.sample), "--role", "raw",
        "--source-kind", "simulation",
        "--source-reference", "spectra-platform poc/_p2/in/ext_two_col.csv",
        "--limitation", "样例数据，仅用于验证适配器接口。")

    workflows = workspace / "workflows"
    workflows.mkdir(parents=True, exist_ok=True)
    for name in ("workflow.yaml", "arspec_config.json"):
        shutil.copyfile(EXAMPLE_DIR / name, workflows / name)

    validated = rwb(workspace, "workflow", "validate", str(workflows / "workflow.yaml"))
    report = rwb(workspace, "workflow", "run", str(workflows / "workflow.yaml"),
                 "--spectra-cli", args.spectra_cli,
                 "--spectra-version", args.spectra_version,
                 "--arspec-cli", args.arspec_cli)

    summary = {
        "workspace": str(workspace),
        "order": validated["order"],
        "workflow_status": report["status"],
        "nodes": {item["node"]: item["status"] for item in report["nodes"]},
        "outputs": {item["node"]: item["outputs"] for item in report["nodes"]},
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "succeeded" else 1


if __name__ == "__main__":
    raise SystemExit(main())
