"""MCP server exposing scoped research operations.

Only operations with a bounded effect are exposed. Tools that would let an
agent approve a scientific conclusion, run external software, write data files
or read another application's database are deliberately absent: an agent may
inspect and report, but the formal decision stays with a person.
"""

from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from .. import doctor as doctor_module
from ..config import Workspace, load_workspace
from ..db import Database
from ..errors import WorkbenchError
from ..gate import Gate
from ..invalidation import Invalidator
from ..registry import Registry
from ..standards import find, load_registry, registry_report

SERVER_NAME = "ai-research-workbench"

# Operations that must never be reachable from an agent.
WITHHELD = (
    "review_approve", "review_release", "review_submit",
    "artifact_generate", "artifact_reuse", "workflow_run", "workflow_cancel",
    "dataset_import", "reference_import_zotero", "project_create",
    "experiment_create", "claim_create", "claim_review", "reference_create",
    "init", "backup", "export",
)

RISK_LEVELS = ("low", "medium", "high")


class Context:
    """The workspace a server works on.

    The SDK runs synchronous tools in a worker thread, and a SQLite connection
    may only be used from the thread that created it. Each call therefore opens
    its own short-lived session instead of sharing one connection.
    """

    def __init__(self, workspace_path: str | Path | Workspace | None = None,
                 standards_root: Path | None = None):
        self.workspace = (workspace_path if isinstance(workspace_path, Workspace)
                          else load_workspace(workspace_path))
        self.standards_root = standards_root or Path(__file__).resolve().parents[3]

    @contextmanager
    def session(self):
        database = Database(self.workspace.database_path)
        try:
            registry = Registry(self.workspace, database)
            yield registry, Gate(registry)
        finally:
            database.close()

    def close(self) -> None:
        """Kept for symmetry; sessions are closed per call."""

    def standards(self):
        return load_registry(self.standards_root)


def _dump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


def _meta(permissions: str, side_effects: str, risk: str, errors: tuple[str, ...]) -> dict:
    if risk not in RISK_LEVELS:
        raise ValueError(f"Unknown risk level: {risk}")
    return {
        "permissions": permissions,
        "side_effects": side_effects,
        "risk_level": risk,
        "error_types": list(errors),
    }


def build_server(context: Context):
    """Create the MCP server with the scoped tool set."""
    from mcp.server import MCPServer

    server = MCPServer(
        name=SERVER_NAME,
        version="0.1.0",
        instructions=(
            "Inspect a local research workspace: projects, experiments, datasets, "
            "artifacts, claims, references, standards and the evidence chain. "
            "Formal approval and release are not available here; they require a person."
        ),
    )

    @server.tool(
        name="workspace_describe",
        description="Configuration and object counts of the open workspace. Read-only.",
        meta=_meta("read workspace configuration and index",
                   "none", "low", ("ConfigError", "StorageError")),
    )
    def workspace_describe() -> str:
        counts: dict[str, int] = {}
        with context.session() as (registry, _):
            for obj in registry.list():
                counts[obj.kind] = counts.get(obj.kind, 0) + 1
        return _dump({
            "workspace_id": context.workspace.config.workspace_id,
            "default_classification": context.workspace.config.default_classification.value,
            "external_transfer": context.workspace.config.external_transfer,
            "object_counts": counts,
        })

    @server.tool(
        name="object_list",
        description="List registered objects of one kind, optionally within a project. Read-only.",
        meta=_meta("read the object index", "none", "low", ("NotFound",)),
    )
    def object_list(kind: str, project_id: str = "") -> str:
        with context.session() as (registry, _):
            objects = registry.list(kind, project_id or None)
        return _dump([{"id": obj.id, "title": obj.title, "status": obj.status.value,
                       "version": obj.version, "project_id": obj.project_id}
                      for obj in objects])

    @server.tool(
        name="object_show",
        description="Full record of one object, including its version history. Read-only.",
        meta=_meta("read the object index", "none", "low", ("NotFound",)),
    )
    def object_show(object_id: str) -> str:
        with context.session() as (registry, _):
            obj = registry.get(object_id)
            payload = obj.model_dump(mode="json")
            payload["versions"] = registry.versions(object_id)
        return _dump(payload)

    @server.tool(
        name="trace_object",
        description="Evidence chain around one object, upstream and downstream. Read-only.",
        meta=_meta("read the object index", "none", "low", ("NotFound",)),
    )
    def trace_object(object_id: str) -> str:
        with context.session() as (registry, _):
            return _dump(registry.trace(object_id))

    @server.tool(
        name="dataset_verify",
        description="Compare registered dataset file digests with the files on disk. Read-only.",
        meta=_meta("read workspace files and the index", "none", "low",
                   ("NotFound", "SafetyError")),
    )
    def dataset_verify(dataset_id: str) -> str:
        from ..hashing import sha256_file
        from ..paths import resolve_within

        with context.session() as (registry, _):
            dataset = registry.get(dataset_id)
            results = []
            for reference in getattr(dataset, "files", []):
                path = resolve_within(context.workspace.root, reference.path)
                actual = sha256_file(path) if path.is_file() else None
                results.append({
                    "path": reference.path, "role": reference.role,
                    "recorded": reference.sha256, "actual": actual,
                    "status": "match" if actual == reference.sha256
                    else "changed" if actual else "missing",
                })
        return _dump({"dataset": dataset_id, "files": results,
                      "verified": all(item["status"] == "match" for item in results)})

    @server.tool(
        name="artifact_inspect",
        description=("One artifact with its machine check, current approval and files. "
                     "Read-only; it does not approve or release anything."),
        meta=_meta("read the object index", "none", "low", ("NotFound",)),
    )
    def artifact_inspect(artifact_id: str) -> str:
        with context.session() as (registry, gate):
            artifact = registry.get(artifact_id)
            payload = artifact.model_dump(mode="json")
            payload["machine_check"] = gate.latest_machine_check(artifact_id)
            payload["approval"] = gate.current_approval(artifact_id)
            payload["files"] = [item.model_dump(mode="json")
                                for item in registry.registered_files(artifact_id)]
        return _dump(payload)

    @server.tool(
        name="review_check",
        description=("What is still missing before an artifact could be released. "
                     "Read-only; the decision itself is not available here."),
        meta=_meta("read the object index", "none", "low", ("NotFound",)),
    )
    def review_check(artifact_id: str) -> str:
        with context.session() as (registry, gate):
            artifact = registry.get(artifact_id)
            machine = gate.latest_machine_check(artifact_id)
            approval = gate.current_approval(artifact_id)
        missing = []
        if machine is None:
            missing.append("machine check for the current content")
        if approval is None:
            missing.append("current human approval")
        if not artifact.standard_id:
            missing.append("bound academic standard version")
        return _dump({"artifact": artifact_id, "state": artifact.state.value,
                      "machine_check": machine, "approval": approval,
                      "missing_for_release": missing})

    @server.tool(
        name="standards_list",
        description="Registered academic standards with their gaps and verification state. Read-only.",
        meta=_meta("read the standards registry", "none", "low", ("NotFound",)),
    )
    def standards_list() -> str:
        return _dump(registry_report(context.standards()))

    @server.tool(
        name="standards_show",
        description="One standard with its rules, anchor and binding problems. Read-only.",
        meta=_meta("read the standards registry", "none", "low", ("NotFound",)),
    )
    def standards_show(standard_id: str) -> str:
        record = find(context.standards(), standard_id)
        payload = record.model_dump(mode="json")
        payload["binding_problems"] = record.binding_problems()
        return _dump(payload)

    @server.tool(
        name="doctor",
        description="Probe this machine: Python, packages, external tools, fonts, capabilities. Read-only.",
        meta=_meta("probe the local environment", "none", "low", ()),
    )
    def doctor() -> str:
        return _dump(doctor_module.doctor(context.workspace, None))

    @server.tool(
        name="knowledge_card",
        description=("Render a literature card for one reference into the workspace "
                     "knowledge directory."),
        meta=_meta("write a Markdown note inside the workspace", "creates a file", "low",
                   ("NotFound", "ValidationError", "SafetyError")),
    )
    def knowledge_card(reference_id: str) -> str:
        from ..knowledge import literature_card, write_note

        with context.session() as (registry, _):
            content = literature_card(registry, reference_id)
        path = write_note(context.workspace, f"card-{reference_id}", content)
        return _dump({"path": str(path), "object": reference_id})

    @server.tool(
        name="knowledge_experiment_report",
        description="Render an experiment report into the workspace knowledge directory.",
        meta=_meta("write a Markdown note inside the workspace", "creates a file", "low",
                   ("NotFound", "ValidationError", "SafetyError")),
    )
    def knowledge_experiment_report(experiment_id: str) -> str:
        from ..knowledge import experiment_report, write_note

        with context.session() as (registry, _):
            content = experiment_report(registry, experiment_id)
        path = write_note(context.workspace, f"experiment-{experiment_id}", content)
        return _dump({"path": str(path), "object": experiment_id})

    @server.tool(
        name="knowledge_weekly",
        description=("Render a period summary from recorded events, artifacts and claims "
                     "into the workspace knowledge directory."),
        meta=_meta("write a Markdown note inside the workspace", "creates a file", "low",
                   ("NotFound", "ValidationError", "SafetyError")),
    )
    def knowledge_weekly(project_id: str, since: str = "", until: str = "") -> str:
        from datetime import date

        from ..knowledge import default_week, weekly_report, write_note

        if since and until:
            start, end = date.fromisoformat(since), date.fromisoformat(until)
        else:
            start, end = default_week()
        with context.session() as (registry, _):
            content = weekly_report(registry, project_id, start, end)
        path = write_note(context.workspace,
                          f"weekly-{start.isoformat()}-{end.isoformat()}", content)
        return _dump({"path": str(path), "since": start.isoformat(), "until": end.isoformat()})

    @server.tool(
        name="invalidate",
        description=("Detect changed inputs and mark affected artifacts stale. "
                     "This changes state: expired approvals are superseded."),
        meta=_meta("read workspace files and write the object index",
                   "marks artifacts stale and supersedes approvals", "medium",
                   ("NotFound", "GateError", "SafetyError")),
    )
    def invalidate(actor: str) -> str:
        with context.session() as (registry, gate):
            report = Invalidator(registry, gate).check(actor)
        return _dump(report.as_dict())

    return server


def main(workspace: str | Path | None = None, standards_root: Path | None = None) -> int:
    """Run the server over stdio."""
    context = Context(workspace, standards_root)
    try:
        build_server(context).run("stdio")
    except WorkbenchError as exc:
        import sys

        print(f"error: {exc}", file=sys.stderr)
        return exc.exit_code
    finally:
        context.close()
    return 0


__all__ = ["build_server", "Context", "main", "SERVER_NAME", "WITHHELD", "RISK_LEVELS"]
