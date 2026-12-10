"""Bridge to the existing generation pipeline in ``04_Toolkit``.

The toolkit keeps its own flat-module layout and its own CLI. This adapter runs
it as a subprocess so the two import namespaces never collide, and so a crash in
the renderer cannot corrupt the research index.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from .errors import WorkbenchError

TOOLKIT_RELATIVE = Path("04_Toolkit")
ENTRY_SCRIPT = "research_workbench.py"
ENVIRONMENT_VARIABLE = "RWB_TOOLKIT"


def find_toolkit(explicit: str | Path | None = None) -> Path:
    """Locate ``04_Toolkit`` without hard-coding a personal absolute path."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    if os.environ.get(ENVIRONMENT_VARIABLE):
        candidates.append(Path(os.environ[ENVIRONMENT_VARIABLE]))
    here = Path.cwd()
    candidates.extend([here, *here.parents])
    package_root = Path(__file__).resolve().parents[2]
    candidates.append(package_root)
    for candidate in candidates:
        toolkit = candidate / TOOLKIT_RELATIVE if candidate.name != TOOLKIT_RELATIVE.name else candidate
        if (toolkit / ENTRY_SCRIPT).is_file():
            return toolkit.resolve()
    raise WorkbenchError(
        "Cannot find 04_Toolkit/research_workbench.py. Pass --toolkit or set RWB_TOOLKIT."
    )


def probe_inkscape(toolkit: Path) -> str | None:
    """Ask the toolkit's own resolver which Inkscape CLI it would use."""
    script = (
        "import json,sys;sys.path.insert(0,sys.argv[1]);"
        "import research_workbench as w;"
        "p=w.inkscape_path(None);print(json.dumps(str(p) if p else None))"
    )
    process = subprocess.run([sys.executable, "-X", "utf8", "-c", script, str(toolkit)],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
    if process.returncode:
        return None
    try:
        return json.loads(process.stdout.strip() or "null")
    except json.JSONDecodeError:
        return None


def run_task(task: Path, output: Path, *, toolkit: Path, inkscape: str | None = None,
             replacements: dict[str, Path] | None = None) -> dict[str, Any]:
    """Run one task file and return the parsed generation report."""
    if output.exists():
        raise WorkbenchError(f"Output directory already exists: {output}")
    command = [sys.executable, "-X", "utf8", str(toolkit / ENTRY_SCRIPT), str(task), "--out", str(output)]
    if inkscape:
        command += ["--inkscape", inkscape]
    for key, path in (replacements or {}).items():
        command.append(f"--replace-input={key}={path}")
    process = subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    report_path = output / "report.json"
    report: dict[str, Any] = {}
    if report_path.is_file():
        report = json.loads(report_path.read_text(encoding="utf-8"))
    return {
        "command": command,
        "exit_code": process.returncode,
        "stdout": process.stdout,
        "stderr": process.stderr,
        "status": report.get("status", "failed" if process.returncode else "unknown"),
        "report_path": str(report_path) if report_path.is_file() else None,
        "report": report,
    }


TOOL_CANDIDATES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    # name -> (executable names on PATH, extra absolute locations to try)
    "inkscape": (("inkscape.com", "inkscape.exe", "inkscape"),
                 (r"C:\Program Files\Inkscape\bin\inkscape.com",)),
    "libreoffice": (("soffice.com", "soffice.exe", "soffice"),
                    (r"C:\Program Files\LibreOffice\program\soffice.com",)),
    "pandoc": (("pandoc.exe", "pandoc"), ()),
    "git": (("git.exe", "git"), ()),
}

VERSION_FLAGS = {
    "inkscape": "--version",
    "libreoffice": "--version",
    "pandoc": "--version",
    "git": "--version",
}


def _probe(executable: str, flag: str) -> bool:
    """Run the tool once; an unusable install must not be reported as available."""
    try:
        process = subprocess.run([executable, flag], capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.SubprocessError):
        return False
    return process.returncode == 0


def verify_tool(tool: str, executable: str) -> bool:
    return _probe(executable, VERSION_FLAGS[tool])


def available_external_tools(extra: dict[str, str | None] | None = None) -> dict[str, str | None]:
    """Executable discovery plus an actual run, so the answer reflects reality.

    Shell shims (``.bat``/``.cmd``) are ignored, matching the toolkit's own
    resolver, because a wrapper cannot be validated as the real CLI.
    ``extra`` supplies candidates the caller already knows about, such as the
    path the toolkit itself would resolve.
    """
    found: dict[str, str | None] = {}
    for tool, (names, extra_locations) in TOOL_CANDIDATES.items():
        candidates = [path for path in (shutil.which(name) for name in names) if path]
        candidates += [path for path in extra_locations if Path(path).is_file()]
        supplied = (extra or {}).get(tool)
        if supplied:
            candidates.insert(0, supplied)
        found[tool] = next(
            (path for path in candidates
             if Path(path).suffix.lower() not in (".bat", ".cmd")
             and _probe(path, VERSION_FLAGS[tool])),
            None,
        )
    return found
