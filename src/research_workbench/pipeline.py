"""The minimal research loop: register data, run a tool, register the artifact.

This is orchestration only. It never decides whether a result is scientifically
correct; it records what ran, on what, with which parameters, and what came out.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import generation
from .config import Workspace
from .errors import WorkbenchError
from .figure_style import apply_to_task, resolve, task_needs_cjk
from .gate import Gate
from .hashing import content_hash
from .models import ArtifactState, RunStatus, utc_now
from .registry import Registry
from .safety import redact
from .standards import StandardRecord
from .task_schema import validate_task

OUTPUT_SUFFIXES = {".svg", ".png", ".pdf", ".pptx", ".docx", ".xlsx", ".csv"}

# Output types whose renderer reads width, text size and font family.
FIGURE_TYPES = {"line", "multipanel", "scatter", "histogram", "heatmap", "bar", "boxplot", "violin"}
LOG_NAMES = {"report.json", "report.md", "render.log"}


def _role_for(path: Path) -> str:
    if path.name in LOG_NAMES or path.suffix == ".log":
        return "log"
    if path.suffix.lower() in OUTPUT_SUFFIXES:
        return "output"
    return "source"


class Loop:
    def __init__(self, workspace: Workspace, registry: Registry, gate: Gate, toolkit: Path):
        self.workspace = workspace
        self.registry = registry
        self.gate = gate
        self.toolkit = toolkit

    def generate(self, *, task: Path, project_id: str, artifact_id: str, title: str,
                 artifact_type: str, actor: str, dataset_ids: list[str] | None = None,
                 standard_id: str | None = None, caption: str | None = None,
                 inkscape: str | None = None, reason: str | None = None,
                 standard: StandardRecord | None = None) -> dict[str, Any]:
        dataset_ids = dataset_ids or []
        task = task.resolve()
        if not task.is_file():
            raise WorkbenchError(f"Task file not found: {task}")
        payload = json.loads(task.read_text(encoding="utf-8-sig"))
        validate_task(payload)
        style = resolve(standard, needs_cjk=task_needs_cjk(payload))
        run_id = self._next_run_id(artifact_id)
        artifact = self.registry.create("artifact", {
            "id": artifact_id,
            "project_id": project_id,
            "title": title,
            "created_by": actor,
            "artifact_type": artifact_type,
            "standard_id": standard_id,
            "caption": caption,
            "limitations": [],
        }, actor)
        run = self.registry.create("run", {
            "id": run_id,
            "project_id": project_id,
            "title": f"{title} — generation run",
            "created_by": actor,
            "tool": "04_Toolkit/research_workbench.py",
            "dataset_ids": dataset_ids,
            "parameters": {"task": self.workspace.relative(task) if task.is_relative_to(self.workspace.root) else task.name},
            "reason": reason,
            "limitations": [],
            "started_at": utc_now(),
            "run_status": RunStatus.running.value,
        }, actor)
        for dataset_id in dataset_ids:
            self.registry.link(dataset_id, run.id, "derived_from", actor)
        self.registry.link(run.id, artifact.id, "produced", actor)

        output = self.workspace.directory("artifacts") / artifact_id / run_id
        run_task_path = self._styled_task(task, payload, style, output)
        result = generation.run_task(run_task_path, output, toolkit=self.toolkit, inkscape=inkscape)
        log_path = self.workspace.directory("runs") / f"{run_id}.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(
            redact(json.dumps({
                "command": result["command"], "exit_code": result["exit_code"],
                "status": result["status"], "stdout": result["stdout"], "stderr": result["stderr"],
            }, ensure_ascii=False, indent=2)),
            encoding="utf-8", newline="\n",
        )

        registered = self._register_outputs(artifact.id, output, actor)
        run_status = RunStatus.succeeded if result["exit_code"] == 0 else RunStatus.failed
        self.registry.update(run.id, {
            "run_status": run_status.value,
            "finished_at": utc_now(),
            "log_path": self.workspace.relative(log_path),
        }, actor)
        self.registry.update(artifact.id, {"run_id": run.id}, actor)

        if style.limitations:
            current = self.registry.get(artifact.id)
            self.registry.update(artifact.id,
                                 {"limitations": [*current.limitations, *style.limitations]}, actor)
        machine = self._machine_check(artifact.id, result, actor)
        return {
            "artifact_id": artifact.id,
            "artifact_state": self.registry.get(artifact.id).state.value,
            "run_id": run.id,
            "run_status": run_status.value,
            "generation_status": result["status"],
            "exit_code": result["exit_code"],
            "output_directory": self.workspace.relative(output),
            "registered_files": [item.path for item in registered],
            "machine_check": machine,
            "figure_style": style.as_dict(),
            "open_items": _open_items(result["report"]),
        }

    @staticmethod
    def _styled_task(task: Path, payload: dict[str, Any], style, output: Path) -> Path:
        """Write the task the toolkit actually runs.

        Inputs are rewritten to absolute paths so the derived file can live
        beside the run output instead of in the user's task directory.
        """
        styled = apply_to_task(payload, style, figure_types=FIGURE_TYPES)
        for entry in styled.get("inputs", []):
            entry["path"] = str((task.parent / entry["path"]).resolve())
        derived = output.with_name(output.name + "-task.json")
        derived.parent.mkdir(parents=True, exist_ok=True)
        derived.write_text(json.dumps(styled, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8", newline="\n")
        return derived

    def _next_run_id(self, artifact_id: str) -> str:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        suffix = content_hash(artifact_id)[:8]
        candidate = f"run-{stamp}-{suffix}"
        counter = 1
        while self.registry.exists(candidate):
            counter += 1
            candidate = f"run-{stamp}-{suffix}-{counter}"
        return candidate

    def _register_outputs(self, artifact_id: str, output: Path, actor: str):
        items = [(self.workspace.relative(path), _role_for(path))
                 for path in sorted(output.rglob("*")) if path.is_file()]
        return self.registry.register_files(artifact_id, items, actor)

    def _machine_check(self, artifact_id: str, result: dict[str, Any], actor: str) -> dict[str, Any]:
        """Structural checks only; scientific correctness stays a human decision."""
        report = result.get("report") or {}
        outputs = report.get("outputs", [])
        issues = {entry.get("id"): entry.get("issues", []) for entry in outputs}
        checks = {
            "generation_status": result["status"],
            "exit_code": result["exit_code"],
            "output_count": len(outputs),
            "outputs_with_issues": {key: value for key, value in issues.items() if value},
            "standard_state": (report.get("standard") or {}).get("state"),
            "review_pending": report.get("review_pending", []),
            "scope": "structure and evidence mapping only; not a scientific review",
        }
        if result["exit_code"] != 0 or result["status"] == "failed":
            outcome = "failed"
        elif any(issues.values()) or result["status"] in {"partial", "draft"}:
            outcome = "findings"
        else:
            outcome = "passed"
        artifact = self.registry.get(artifact_id)
        if artifact.state is ArtifactState.draft:
            self.gate.record_generation(artifact_id, actor)
        self.gate.record_machine_check(artifact_id, checks, outcome, actor)
        return {"result": outcome, "checks": checks}


def _open_items(report: dict[str, Any]) -> list[str]:
    items = list(report.get("review_pending", []))
    for entry in report.get("outputs", []):
        for issue in entry.get("issues", []):
            items.append(f"{entry.get('id')}: {issue}")
    return items
