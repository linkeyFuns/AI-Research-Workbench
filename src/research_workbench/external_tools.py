"""Adapters for the two external research repositories.

Both interfaces were executed before these adapters were written:

- ``spectra run --out DIR --recipe NAME --json MANIFEST PATHS...`` prints a
  per-input manifest with ``status``, ``fidelity``, ``outputs``, ``notes``,
  ``output_signature`` and ``output_stale``.
- ``arspec run synthetic SPEC.json`` prints a receipt summary and writes
  ``manifest.json``, ``receipt.json``, ``result.json``, ``result.npz`` and
  ``run.input.json``. The command states that no scientific validation is
  implied.

Executables are supplied by the operator when the tool registry is built, not
by the workflow file, so a workflow definition cannot choose an arbitrary
command to run.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .errors import ValidationError, WorkbenchError
from .paths import resolve_within
from .workflow_run import ToolRegistry, ToolRequest, ToolResult

DEFAULT_TIMEOUT = 1800


def _run(command: list[str], timeout: int) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        raise WorkbenchError(f"external tool could not be started: {exc}") from None


def _mapped_outputs(request: ToolRequest, base: Path, output_map: dict) -> dict[str, Path]:
    outputs: dict[str, Path] = {}
    for name in request.node.outputs:
        relative = output_map.get(name)
        if not isinstance(relative, str):
            raise ValidationError(f"params.output_map has no entry for declared output {name!r}")
        path = base / relative
        if not path.exists():
            raise ValidationError(f"External tool did not produce {name!r} at {relative}")
        outputs[name] = path
    return outputs


class SpectraRunAdapter:
    """Run one spectra-platform recipe over this node's inputs."""

    name = "spectra_run"

    def __init__(self, executable: str, version: str):
        self.executable = executable
        self._version = version

    def version(self) -> str:
        return self._version

    def run(self, request: ToolRequest) -> ToolResult:
        recipe = request.params.get("recipe")
        if not isinstance(recipe, str) or not recipe:
            raise ValidationError("spectra_run needs params.recipe")
        output_map = request.params.get("output_map")
        if not isinstance(output_map, dict):
            raise ValidationError("spectra_run needs params.output_map for each declared output")
        if not request.inputs:
            raise ValidationError("spectra_run needs at least one node input")

        manifest_path = request.output_dir.with_name(request.output_dir.name + "-manifest.json")
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        command = [self.executable, "run", "--out", str(request.output_dir),
                   "--recipe", recipe, "--json", str(manifest_path)]
        for name in sorted(request.inputs):
            command.append(str(request.inputs[name]))
        process = _run(command, request.node.timeout_seconds or DEFAULT_TIMEOUT)
        log = json.dumps({"command": command, "exit_code": process.returncode,
                          "stdout": process.stdout, "stderr": process.stderr},
                         ensure_ascii=False, indent=2)
        if process.returncode != 0:
            raise WorkbenchError(f"spectra run exited with {process.returncode}")

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        rows = manifest.get("rows", [])
        failed = [row for row in rows if row.get("status") != "ok"]
        if failed:
            raise WorkbenchError(
                "spectra reported failed inputs: "
                + ", ".join(f"{row.get('path')} ({row.get('code')})" for row in failed)
            )
        limitations = ["spectra does not judge physical correctness; it only keeps the "
                       "processing conventions consistent and reproducible"]
        for row in rows:
            limitations.extend(row.get("notes", []))
        return ToolResult(outputs=_mapped_outputs(request, request.output_dir, output_map),
                          log=log, limitations=limitations)


class ArspecSyntheticAdapter:
    """Run an explicitly synthetic ArSpecTwin run from a workspace config."""

    name = "arspec_synthetic"

    def __init__(self, executable: str, version: str):
        self.executable = executable
        self._version = version

    def version(self) -> str:
        return self._version

    def run(self, request: ToolRequest) -> ToolResult:
        config = request.params.get("config")
        if not isinstance(config, str) or not config:
            raise ValidationError("arspec_synthetic needs params.config (workspace-relative path)")
        config_path = resolve_within(request.workspace.root, config)
        if not config_path.is_file():
            raise ValidationError(f"Config not found in the workspace: {config}")
        output_map = request.params.get("output_map")
        if not isinstance(output_map, dict):
            raise ValidationError("arspec_synthetic needs params.output_map for each declared output")

        reports = request.output_dir.with_name(request.output_dir.name + "-reports")
        reports.mkdir(parents=True, exist_ok=True)
        spec = {
            "schema_version": "1.0.0",
            "config": str(config_path),
            "output": str(request.output_dir),
            "reports_root": str(reports),
            "expected_sha256": request.params.get("expected_sha256"),
        }
        spec_path = request.output_dir.with_name(request.output_dir.name + "-spec.json")
        spec_path.parent.mkdir(parents=True, exist_ok=True)
        spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8", newline="\n")

        command = [self.executable, "run", "synthetic", str(spec_path)]
        process = _run(command, request.node.timeout_seconds or DEFAULT_TIMEOUT)
        log = json.dumps({"command": command, "exit_code": process.returncode,
                          "stdout": process.stdout, "stderr": process.stderr},
                         ensure_ascii=False, indent=2)
        if process.returncode != 0:
            raise WorkbenchError(f"arspec run synthetic exited with {process.returncode}")

        summary = json.loads(process.stdout.strip() or "{}")
        if summary.get("status") != "valid":
            raise WorkbenchError(f"arspec reported status {summary.get('status')!r}")
        limitations = ["ArSpecTwin states that no scientific validation is implied by a "
                       "synthetic run", "synthetic_test_only is true for this run"]
        return ToolResult(outputs=_mapped_outputs(request, request.output_dir, output_map),
                          log=log, limitations=limitations)


def verify_external_tool(executable: str) -> bool:
    """Run ``--help`` once; an unusable executable must not be registered."""
    try:
        return _run([executable, "--help"], 300).returncode == 0
    except WorkbenchError:
        return False


def detect_arspec_version(executable: str) -> str:
    """``arspec info`` prints the version on its first line."""
    process = _run([executable, "info"], 300)
    first = (process.stdout or "").strip().splitlines()
    if not first:
        raise WorkbenchError("arspec info produced no output")
    return first[0].strip()


def register_external_tools(registry: ToolRegistry, *, spectra: tuple[str, str] | None = None,
                            arspec: str | None = None) -> ToolRegistry:
    """Add the external adapters that the operator explicitly configured."""
    if spectra is not None:
        executable, version = spectra
        registry.register(SpectraRunAdapter(executable, version))
    if arspec is not None:
        registry.register(ArspecSyntheticAdapter(arspec, detect_arspec_version(arspec)))
    return registry
