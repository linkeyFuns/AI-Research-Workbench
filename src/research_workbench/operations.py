"""The scoped operations every entry point shares.

The CLI, the MCP server and the HTTP API all call these functions, so an
operation cannot drift between interfaces. Each operation states its
permissions, side effects, risk level and error types once, here.
"""

from __future__ import annotations

import inspect
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, Callable

from . import doctor as doctor_module
from .config import Workspace, load_workspace
from .db import Database
from .errors import ValidationError
from .gate import Gate
from .hashing import sha256_file
from .invalidation import Invalidator
from .knowledge import experiment_report, literature_card, weekly_report, write_note
from .paths import resolve_within
from .registry import Registry
from .standards import find, load_registry, registry_report

RISK_LEVELS = ("low", "medium", "high")


@dataclass(frozen=True)
class Operation:
    name: str
    description: str
    permissions: str
    side_effects: str
    risk_level: str
    error_types: tuple[str, ...]
    handler: Callable[..., Any]

    @property
    def parameters(self) -> list[dict[str, Any]]:
        """Arguments the operation takes, derived from its own signature."""
        signature = inspect.signature(self.handler)
        result = []
        for name, parameter in signature.parameters.items():
            if name == "session":
                continue
            annotation = parameter.annotation
            if annotation is inspect.Parameter.empty:
                type_name = "str"
            elif isinstance(annotation, str):
                # ``from __future__ import annotations`` leaves these as text.
                type_name = annotation
            else:
                type_name = getattr(annotation, "__name__", "str")
            result.append({
                "name": name,
                "required": parameter.default is inspect.Parameter.empty,
                "default": None if parameter.default is inspect.Parameter.empty else parameter.default,
                "type": type_name,
            })
        return result

    @property
    def meta(self) -> dict[str, Any]:
        return {
            "permissions": self.permissions,
            "side_effects": self.side_effects,
            "risk_level": self.risk_level,
            "error_types": list(self.error_types),
        }


class Session:
    """One workspace, opened per call so no connection crosses a thread."""

    def __init__(self, workspace: Workspace, standards_root: Path):
        self.workspace = workspace
        self.standards_root = standards_root
        self.database = Database(workspace.database_path)
        self.registry = Registry(workspace, self.database)
        self.gate = Gate(self.registry)

    def close(self) -> None:
        self.database.close()

    def __enter__(self) -> "Session":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def standards(self):
        return load_registry(self.standards_root)


def _dump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


def _workspace_describe(session: Session) -> str:
    counts: dict[str, int] = {}
    for obj in session.registry.list():
        counts[obj.kind] = counts.get(obj.kind, 0) + 1
    return _dump({
        "workspace_id": session.workspace.config.workspace_id,
        "default_classification": session.workspace.config.default_classification.value,
        "external_transfer": session.workspace.config.external_transfer,
        "object_counts": counts,
    })


def _object_list(session: Session, kind: str, project_id: str = "") -> str:
    objects = session.registry.list(kind, project_id or None)
    return _dump([{"id": obj.id, "title": obj.title, "status": obj.status.value,
                   "version": obj.version, "project_id": obj.project_id} for obj in objects])


def _object_show(session: Session, object_id: str) -> str:
    obj = session.registry.get(object_id)
    payload = obj.model_dump(mode="json")
    payload["versions"] = session.registry.versions(object_id)
    return _dump(payload)


def _trace_object(session: Session, object_id: str) -> str:
    return _dump(session.registry.trace(object_id))


def _dataset_verify(session: Session, dataset_id: str) -> str:
    dataset = session.registry.get(dataset_id)
    results = []
    for reference in getattr(dataset, "files", []):
        path = resolve_within(session.workspace.root, reference.path)
        actual = sha256_file(path) if path.is_file() else None
        results.append({
            "path": reference.path, "role": reference.role,
            "recorded": reference.sha256, "actual": actual,
            "status": "match" if actual == reference.sha256
            else "changed" if actual else "missing",
        })
    return _dump({"dataset": dataset_id, "files": results,
                  "verified": all(item["status"] == "match" for item in results)})


def _artifact_inspect(session: Session, artifact_id: str) -> str:
    artifact = session.registry.get(artifact_id)
    payload = artifact.model_dump(mode="json")
    payload["machine_check"] = session.gate.latest_machine_check(artifact_id)
    payload["approval"] = session.gate.current_approval(artifact_id)
    payload["files"] = [item.model_dump(mode="json")
                        for item in session.registry.registered_files(artifact_id)]
    return _dump(payload)


def _review_check(session: Session, artifact_id: str) -> str:
    artifact = session.registry.get(artifact_id)
    machine = session.gate.latest_machine_check(artifact_id)
    approval = session.gate.current_approval(artifact_id)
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


def _standards_list(session: Session) -> str:
    return _dump(registry_report(session.standards()))


def _standards_show(session: Session, standard_id: str) -> str:
    record = find(session.standards(), standard_id)
    payload = record.model_dump(mode="json")
    payload["binding_problems"] = record.binding_problems()
    return _dump(payload)


def _doctor(session: Session) -> str:
    return _dump(doctor_module.doctor(session.workspace, None))


def _knowledge_card(session: Session, reference_id: str) -> str:
    content = literature_card(session.registry, reference_id)
    path = write_note(session.workspace, f"card-{reference_id}", content)
    return _dump({"path": str(path), "object": reference_id})


def _knowledge_experiment_report(session: Session, experiment_id: str) -> str:
    content = experiment_report(session.registry, experiment_id)
    path = write_note(session.workspace, f"experiment-{experiment_id}", content)
    return _dump({"path": str(path), "object": experiment_id})


def _knowledge_weekly(session: Session, project_id: str, since: str = "", until: str = "") -> str:
    if since and until:
        start, end = date.fromisoformat(since), date.fromisoformat(until)
    else:
        from .knowledge import default_week

        start, end = default_week()
    content = weekly_report(session.registry, project_id, start, end)
    path = write_note(session.workspace, f"weekly-{start.isoformat()}-{end.isoformat()}", content)
    return _dump({"path": str(path), "since": start.isoformat(), "until": end.isoformat()})


def _invalidate(session: Session, actor: str) -> str:
    return _dump(Invalidator(session.registry, session.gate).check(actor).as_dict())


OPERATIONS: tuple[Operation, ...] = (
    Operation("workspace_describe",
              "Configuration and object counts of the open workspace. Read-only.",
              "read workspace configuration and index", "none", "low",
              ("ConfigError", "StorageError"), _workspace_describe),
    Operation("object_list",
              "List registered objects of one kind, optionally within a project. Read-only.",
              "read the object index", "none", "low", ("NotFound",), _object_list),
    Operation("object_show",
              "Full record of one object, including its version history. Read-only.",
              "read the object index", "none", "low", ("NotFound",), _object_show),
    Operation("trace_object",
              "Evidence chain around one object, upstream and downstream. Read-only.",
              "read the object index", "none", "low", ("NotFound",), _trace_object),
    Operation("dataset_verify",
              "Compare registered dataset file digests with the files on disk. Read-only.",
              "read workspace files and the index", "none", "low",
              ("NotFound", "SafetyError"), _dataset_verify),
    Operation("artifact_inspect",
              "One artifact with its machine check, current approval and files. Read-only.",
              "read the object index", "none", "low", ("NotFound",), _artifact_inspect),
    Operation("review_check",
              "What is still missing before an artifact could be released. Read-only.",
              "read the object index", "none", "low", ("NotFound",), _review_check),
    Operation("standards_list",
              "Registered academic standards with their gaps and verification state. Read-only.",
              "read the standards registry", "none", "low", ("NotFound",), _standards_list),
    Operation("standards_show",
              "One standard with its rules, anchor and binding problems. Read-only.",
              "read the standards registry", "none", "low", ("NotFound",), _standards_show),
    Operation("doctor",
              "Probe this machine: Python, packages, external tools, fonts, capabilities. Read-only.",
              "probe the local environment", "none", "low", (), _doctor),
    Operation("knowledge_card",
              "Render a literature card for one reference into the workspace knowledge directory.",
              "write a Markdown note inside the workspace", "creates a file", "low",
              ("NotFound", "ValidationError", "SafetyError"), _knowledge_card),
    Operation("knowledge_experiment_report",
              "Render an experiment report into the workspace knowledge directory.",
              "write a Markdown note inside the workspace", "creates a file", "low",
              ("NotFound", "ValidationError", "SafetyError"), _knowledge_experiment_report),
    Operation("knowledge_weekly",
              "Render a period summary into the workspace knowledge directory.",
              "write a Markdown note inside the workspace", "creates a file", "low",
              ("NotFound", "ValidationError", "SafetyError"), _knowledge_weekly),
    Operation("invalidate",
              "Detect changed inputs and mark affected artifacts stale.",
              "read workspace files and write the object index",
              "marks artifacts stale and supersedes approvals", "medium",
              ("NotFound", "GateError", "SafetyError"), _invalidate),
)

# Operations that must never be reachable from an agent or an HTTP client.
WITHHELD = (
    "review_approve", "review_release", "review_submit",
    "artifact_generate", "artifact_reuse", "workflow_run", "workflow_cancel",
    "dataset_import", "reference_import_zotero", "project_create",
    "experiment_create", "claim_create", "claim_review", "reference_create",
    "init", "backup", "export",
)


def open_session(workspace_path: str | Path | Workspace | None,
                 standards_root: Path | None = None) -> Session:
    workspace = (workspace_path if isinstance(workspace_path, Workspace)
                 else load_workspace(workspace_path))
    root = standards_root or Path(__file__).resolve().parents[2]
    return Session(workspace, root)


def validate_operations() -> None:
    for operation in OPERATIONS:
        if operation.risk_level not in RISK_LEVELS:
            raise ValidationError(f"{operation.name}: unknown risk level")
        if operation.name in WITHHELD:
            raise ValidationError(f"{operation.name} must not be an exposed operation")


__all__ = ["Operation", "Session", "OPERATIONS", "WITHHELD", "RISK_LEVELS",
           "open_session", "validate_operations"]
