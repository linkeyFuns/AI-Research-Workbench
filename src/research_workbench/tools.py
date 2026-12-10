"""Tool adapters a workflow node can run.

Only adapters with a verified interface are registered. External repositories
whose commands have not been executed are deliberately absent rather than
stubbed, so a workflow cannot appear to integrate something that was never run.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import generation
from .errors import ValidationError, WorkbenchError
from .paths import resolve_within
from .workflow_run import ToolRegistry, ToolRequest, ToolResult


class WorkbenchGenerateAdapter:
    """Run one ``04_Toolkit`` task file and map its files to declared outputs."""

    name = "workbench_generate"

    def __init__(self, toolkit: Path, inkscape: str | None = None):
        self.toolkit = toolkit
        self.inkscape = inkscape

    def version(self) -> str:
        return "04_Toolkit/research_workbench.py"

    def run(self, request: ToolRequest) -> ToolResult:
        task = request.params.get("task")
        if not isinstance(task, str) or not task:
            raise ValidationError("workbench_generate needs params.task (workspace-relative path)")
        task_path = resolve_within(request.workspace.root, task)
        if not task_path.is_file():
            raise ValidationError(f"Task file not found in the workspace: {task}")
        output_map = request.params.get("output_map")
        if not isinstance(output_map, dict):
            raise ValidationError("workbench_generate needs params.output_map for each declared output")

        bindings = request.params.get("input_bindings") or {}
        if bindings:
            task_path = self._bind_inputs(task_path, bindings, request)

        result = generation.run_task(task_path, request.output_dir, toolkit=self.toolkit,
                                     inkscape=self.inkscape)
        log = json.dumps({
            "command": result["command"], "exit_code": result["exit_code"],
            "status": result["status"], "stdout": result["stdout"], "stderr": result["stderr"],
        }, ensure_ascii=False, indent=2)
        if result["exit_code"] != 0:
            raise WorkbenchError(f"generation exited with {result['exit_code']}: {result['status']}")

        outputs: dict[str, Path] = {}
        for name in request.node.outputs:
            relative = output_map.get(name)
            if not isinstance(relative, str):
                raise ValidationError(f"params.output_map has no entry for declared output {name!r}")
            path = request.output_dir / relative
            if not path.exists():
                raise ValidationError(f"Generated output {name!r} is missing at {relative}")
            outputs[name] = path
        return ToolResult(outputs=outputs, log=log,
                          limitations=["generation status is not a scientific review"])

    @staticmethod
    def _bind_inputs(task_path: Path, bindings: dict[str, str], request: ToolRequest) -> Path:
        """Write a derived task file whose inputs point at this node's resolved inputs.

        The task template stays unchanged on disk; only the copy that is actually
        run carries the bound paths, so a rerun always reflects the current inputs.
        """
        payload = json.loads(task_path.read_text(encoding="utf-8-sig"))
        for entry in payload.get("inputs", []):
            name = bindings.get(entry["id"])
            if name is None:
                continue
            if name not in request.inputs:
                raise ValidationError(f"input_bindings refers to unknown node input {name!r}")
            entry["path"] = str(request.inputs[name])
        derived = request.output_dir.with_name(request.output_dir.name + "-task.json")
        derived.parent.mkdir(parents=True, exist_ok=True)
        derived.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8", newline="\n")
        return derived


def default_tools(toolkit: Path, inkscape: str | None = None) -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(WorkbenchGenerateAdapter(toolkit, inkscape))
    return registry
