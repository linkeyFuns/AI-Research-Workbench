"""Capability probe.

Reports what this machine can actually do. A missing tool is reported as
unavailable with a suggestion; it is never silently treated as working.
"""

from __future__ import annotations

import importlib.metadata as metadata
import platform
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .config import Workspace
from .generation import available_external_tools, probe_inkscape
from .safety import redact

PACKAGES = ("pydantic", "PyYAML", "matplotlib", "Pillow", "python-pptx", "PyMuPDF")

# Exactly the candidates 04_Toolkit/research_layout.py accepts, so the probe
# answers the same question the renderer will ask.
CJK_FONT_CANDIDATES = ("Microsoft YaHei", "Noto Sans CJK SC", "SimHei", "Arial Unicode MS")

CAPABILITIES: tuple[tuple[str, str, str, str], ...] = (
    ("figure_generation", "matplotlib", "Scientific plots from CSV data",
     "pip install 'ai-research-workbench[generation]'"),
    ("slide_generation", "python-pptx", "Native editable PPTX decks",
     "pip install 'ai-research-workbench[generation]'"),
    ("svg_export", "inkscape", "SVG to PDF/PNG export for diagrams, composites and posters",
     "Install Inkscape and put inkscape.com on PATH, or pass --inkscape"),
    ("pdf_inspection", "PyMuPDF", "PDF page size and page-count checks",
     "pip install 'ai-research-workbench[generation]'"),
    ("office_conversion", "libreoffice", "Office format conversion and rendering",
     "Install LibreOffice if you need DOCX/PPTX rendering checks"),
    ("markdown_conversion", "pandoc", "Markdown to DOCX/PDF conversion",
     "Install pandoc if you need document conversion"),
)


def package_versions() -> dict[str, str | None]:
    versions: dict[str, str | None] = {}
    for name in PACKAGES:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def font_report() -> dict[str, Any]:
    try:
        from matplotlib import font_manager
    except ImportError:
        return {"checked": False, "reason": "matplotlib is not installed", "cjk_fonts": []}
    installed = {font.name for font in font_manager.fontManager.ttflist}
    return {
        "checked": True,
        "cjk_fonts": sorted(name for name in CJK_FONT_CANDIDATES if name in installed),
        "installed_font_count": len(installed),
    }


def workspace_report(workspace: Workspace | None) -> dict[str, Any]:
    if workspace is None:
        return {"configured": False}
    missing = [name for name, path in workspace.all_directories().items() if not path.is_dir()]
    return {
        "configured": True,
        "workspace_id": workspace.config.workspace_id,
        "default_classification": workspace.config.default_classification.value,
        "external_transfer": workspace.config.external_transfer,
        "database_present": workspace.database_path.is_file(),
        "missing_directories": missing,
    }


def doctor(workspace: Workspace | None = None, toolkit: Path | None = None) -> dict[str, Any]:
    versions = package_versions()
    # The pipeline uses whatever the toolkit itself resolves, so ask it first.
    toolkit_inkscape = probe_inkscape(toolkit) if toolkit is not None else None
    tools = available_external_tools({"inkscape": toolkit_inkscape})
    capabilities = []
    for name, requirement, purpose, suggestion in CAPABILITIES:
        if requirement in tools:
            available, detail = tools[requirement] is not None, tools[requirement]
        else:
            available, detail = versions.get(requirement) is not None, versions.get(requirement)
        capabilities.append({
            "capability": name,
            "purpose": purpose,
            "requires": requirement,
            "available": bool(available),
            "detail": detail,
            "suggestion": None if available else suggestion,
        })
    pipeline_available = toolkit is not None and (toolkit / "research_workbench.py").is_file()
    capabilities.append({
        "capability": "generation_pipeline",
        "purpose": "Run 04_Toolkit/research_workbench.py to produce figures, decks and posters",
        "requires": "04_Toolkit",
        "available": pipeline_available,
        "detail": str(toolkit) if pipeline_available else None,
        "suggestion": None if pipeline_available else "Pass --toolkit or set RWB_TOOLKIT to the repository root",
    })
    return {
        "workbench_version": __version__,
        "python": {
            "version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "executable": redact(sys.executable),
        },
        "platform": {"system": platform.system(), "release": platform.release(),
                     "machine": platform.machine()},
        "packages": versions,
        "external_tools": tools,
        "fonts": font_report(),
        "workspace": workspace_report(workspace),
        "capabilities": capabilities,
        "unavailable": [item["capability"] for item in capabilities if not item["available"]],
    }


def format_doctor(report: dict[str, Any]) -> str:
    lines = [
        f"AI Research Workbench {report['workbench_version']}",
        f"Python {report['python']['version']} ({report['python']['implementation']}) "
        f"on {report['platform']['system']} {report['platform']['machine']}",
        "",
        "Packages:",
    ]
    for name, version in report["packages"].items():
        lines.append(f"  {name}: {version or 'not installed'}")
    lines += ["", "External tools:"]
    for name, path in report["external_tools"].items():
        lines.append(f"  {name}: {'found' if path else 'not found'}")
    fonts = report["fonts"]
    lines += ["", "Fonts:"]
    if fonts.get("checked"):
        lines.append(f"  installed families: {fonts['installed_font_count']}")
        lines.append(f"  CJK candidates present: {', '.join(fonts['cjk_fonts']) or 'none'}")
    else:
        lines.append(f"  not checked ({fonts.get('reason')})")
    workspace = report["workspace"]
    lines += ["", "Workspace:"]
    if workspace.get("configured"):
        lines.append(f"  id: {workspace['workspace_id']}")
        lines.append(f"  default classification: {workspace['default_classification']}")
        lines.append(f"  external transfer: {workspace['external_transfer']}")
        lines.append(f"  database: {'present' if workspace['database_present'] else 'not created yet'}")
        if workspace["missing_directories"]:
            lines.append(f"  missing directories: {', '.join(workspace['missing_directories'])}")
    else:
        lines.append("  not configured (run 'rwb init')")
    lines += ["", "Capabilities:"]
    for item in report["capabilities"]:
        mark = "available" if item["available"] else "UNAVAILABLE"
        lines.append(f"  [{mark}] {item['capability']} - {item['purpose']}")
        if not item["available"]:
            lines.append(f"      fix: {item['suggestion']}")
    return "\n".join(lines)
