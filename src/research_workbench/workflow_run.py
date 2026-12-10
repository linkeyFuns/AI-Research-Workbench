"""Serial DAG execution with content-addressed caching and failure propagation.

Phase one is a stable serial run: nodes execute in topological order, an
independent branch keeps going when another branch fails, and a node whose
inputs or parameters changed is never served from cache.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from .config import Workspace
from .db import Database
from .errors import ValidationError, WorkbenchError
from .gate import Gate
from .hashing import content_hash, sha256_file
from .models import utc_now
from .paths import resolve_within
from .registry import Registry
from .workflow import (WorkflowDefinition, WorkflowNode, topological_order,
                       validate_dependencies)

NODE_STATUSES = ("pending", "running", "succeeded", "cached", "awaiting_review",
                 "failed", "blocked", "skipped", "cancelled")

# Outcomes that may be reused when a run is resumed.
REUSABLE = {"succeeded", "cached"}


@dataclass
class ToolRequest:
    node: WorkflowNode
    inputs: dict[str, Path]
    output_dir: Path
    workspace: Workspace
    params: dict[str, Any]
    environment: dict[str, str]


@dataclass
class ToolResult:
    outputs: dict[str, Path]
    log: str
    limitations: list[str] = field(default_factory=list)


class ToolAdapter(Protocol):
    name: str

    def version(self) -> str: ...

    def run(self, request: ToolRequest) -> ToolResult: ...


class ToolRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, ToolAdapter] = {}

    def register(self, adapter: ToolAdapter) -> None:
        self._adapters[adapter.name] = adapter

    def get(self, name: str) -> ToolAdapter:
        try:
            return self._adapters[name]
        except KeyError:
            known = ", ".join(sorted(self._adapters)) or "none"
            raise ValidationError(f"Unknown tool {name!r}; registered tools: {known}") from None

    def names(self) -> list[str]:
        return sorted(self._adapters)


def digest_of(path: Path) -> str:
    """Digest of a file, or of a directory's contents when ``path`` is a folder."""
    if path.is_dir():
        entries = []
        for item in sorted(path.rglob("*")):
            if item.is_file():
                entries.append([item.relative_to(path).as_posix(), sha256_file(item)])
        return content_hash(entries)
    return sha256_file(path)


@dataclass
class NodeOutcome:
    node_id: str
    status: str
    cache_key: str | None = None
    outputs: dict[str, str] = field(default_factory=dict)
    log: str = ""
    attempts: int = 0
    artifact_id: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "node": self.node_id, "status": self.status, "cache_key": self.cache_key,
            "outputs": self.outputs, "log": self.log, "attempts": self.attempts,
            "artifact_id": self.artifact_id,
        }


class WorkflowRunner:
    def __init__(self, workspace: Workspace, registry: Registry, gate: Gate,
                 tools: ToolRegistry, code_revision: str | None = None):
        self.workspace = workspace
        self.registry = registry
        self.gate = gate
        self.tools = tools
        self.code_revision = code_revision

    def cancel_path(self, run_id: str) -> Path:
        return self.workspace.directory("runs") / f"{run_id}.cancel"

    def request_cancel(self, run_id: str) -> Path:
        """Ask a running workflow to stop before its next node."""
        path = self.cancel_path(run_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(utc_now(), encoding="utf-8", newline="\n")
        return path

    def is_cancelled(self, run_id: str) -> bool:
        return self.cancel_path(run_id).is_file()

    def previous_outcomes(self, run_id: str) -> dict[str, NodeOutcome]:
        """The last recorded outcome for each node of an earlier attempt."""
        rows = self.registry.db.execute(
            "SELECT node_id, status, cache_key, outputs, log, attempts, artifact_id "
            "FROM workflow_nodes WHERE run_id = ? ORDER BY id", (run_id,))
        latest: dict[str, NodeOutcome] = {}
        for row in rows:
            latest[row["node_id"]] = NodeOutcome(
                row["node_id"], row["status"], row["cache_key"],
                json.loads(row["outputs"]), row["log"], row["attempts"],
                row["artifact_id"])
        return latest

    def _reusable(self, outcome: NodeOutcome) -> bool:
        if outcome.status not in REUSABLE or not outcome.outputs:
            return False
        return all((self.workspace.root / relative).exists()
                   for relative in outcome.outputs.values())

    def run(self, definition: WorkflowDefinition, actor: str, run_id: str,
            *, resume: bool = False) -> dict[str, Any]:
        validate_dependencies(definition)
        order = topological_order(definition)
        if resume:
            # Resuming is an explicit instruction to continue, so an earlier
            # cancellation request no longer applies.
            self.cancel_path(run_id).unlink(missing_ok=True)
        earlier = self.previous_outcomes(run_id) if resume else {}
        outcomes: dict[str, NodeOutcome] = {}
        cancelled = False
        for node_id in order:
            node = definition.node(node_id)
            if self.is_cancelled(run_id):
                cancelled = True
            if cancelled:
                outcomes[node_id] = NodeOutcome(
                    node_id, "cancelled", log="the run was cancelled before this node")
                self._record(run_id, definition.id, outcomes[node_id])
                continue
            previous = earlier.get(node_id)
            if previous is not None and self._reusable(previous):
                outcomes[node_id] = NodeOutcome(
                    node_id, previous.status, previous.cache_key, previous.outputs,
                    f"resumed from the earlier attempt: {previous.log}",
                    previous.attempts, previous.artifact_id)
                self._record(run_id, definition.id, outcomes[node_id])
                continue
            blocked_by = self._blocking_upstream(definition, node, outcomes)
            if blocked_by:
                outcomes[node_id] = NodeOutcome(node_id, "blocked",
                                                log=f"blocked by {', '.join(sorted(blocked_by))}")
                self._record(run_id, definition.id, outcomes[node_id])
                continue
            outcomes[node_id] = self._execute(definition, node, actor, run_id, outcomes)
            self._record(run_id, definition.id, outcomes[node_id])
        return {
            "run_id": run_id,
            "workflow": definition.id,
            "order": order,
            "nodes": [outcomes[node_id].as_dict() for node_id in order],
            "status": self._overall(outcomes),
        }

    # ----------------------------------------------------------------- nodes

    def _blocking_upstream(self, definition: WorkflowDefinition, node: WorkflowNode,
                           outcomes: dict[str, NodeOutcome]) -> set[str]:
        blockers: set[str] = set()
        for dependency in node.depends_on:
            outcome = outcomes.get(dependency)
            if outcome is None:
                continue
            if outcome.status in {"failed", "blocked", "awaiting_review", "cancelled"}:
                blockers.add(dependency)
        for item in node.inputs:
            if item.from_node and outcomes.get(item.from_node) is None:
                blockers.add(item.from_node)
        return blockers

    def _execute(self, definition: WorkflowDefinition, node: WorkflowNode,
                 actor: str, run_id: str, outcomes: dict[str, NodeOutcome]) -> NodeOutcome:
        try:
            adapter = self.tools.get(node.tool)
        except WorkbenchError as exc:
            return NodeOutcome(node.id, "failed", log=f"unknown tool: {exc}")
        try:
            inputs = self._resolve_inputs(node, outcomes)
        except WorkbenchError as exc:
            return NodeOutcome(node.id, "failed", log=f"input resolution failed: {exc}")
        try:
            cache_key = self._cache_key(node, adapter, inputs)
        except WorkbenchError as exc:
            return NodeOutcome(node.id, "failed", log=f"cache key failed: {exc}")

        cached = self._reuse(definition.id, node, cache_key)
        if cached is not None:
            return NodeOutcome(node.id, "cached", cache_key=cache_key, outputs=cached,
                               log="reused a cached result with identical inputs, parameters and tool version")

        # The directory is deliberately not created here: an adapter that needs a
        # fresh delivery directory must be able to refuse to reuse one.
        output_dir = self.workspace.directory("runs") / run_id / node.id
        request = ToolRequest(node=node, inputs=inputs, output_dir=output_dir,
                              workspace=self.workspace, params=node.params,
                              environment=node.environment)
        last_error = ""
        for attempt in range(1, node.max_attempts + 1):
            try:
                result = adapter.run(request)
            except Exception as exc:  # a tool failure must not abort the whole run
                last_error = f"{type(exc).__name__}: {exc}"
                continue
            missing = [name for name in node.outputs if name not in result.outputs]
            if missing:
                return NodeOutcome(node.id, "failed", cache_key=cache_key, attempts=attempt,
                                   log=f"tool did not produce declared outputs: {', '.join(missing)}")
            outputs = {name: self.workspace.relative(result.outputs[name]) for name in node.outputs}
            outcome = NodeOutcome(node.id, "succeeded", cache_key=cache_key, outputs=outputs,
                                  log=result.log, attempts=attempt)
            self._store_cache(definition.id, node.id, cache_key, result.outputs, result.limitations)
            if node.requires_review:
                outcome.artifact_id = self._register_for_review(node, outputs, actor, run_id)
                outcome.status = "awaiting_review"
            return outcome
        return NodeOutcome(node.id, "failed", cache_key=cache_key, attempts=node.max_attempts,
                           log=last_error or "tool failed without a message")

    def _resolve_inputs(self, node: WorkflowNode,
                        outcomes: dict[str, NodeOutcome]) -> dict[str, Path]:
        resolved: dict[str, Path] = {}
        for item in node.inputs:
            if item.path is not None:
                path = resolve_within(self.workspace.root, item.path)
            elif item.dataset is not None:
                dataset = self.registry.get(item.dataset)
                files = getattr(dataset, "files", [])
                if not files:
                    raise ValidationError(f"Dataset {item.dataset} has no registered files")
                path = resolve_within(self.workspace.root, files[0].path)
            else:
                produced = (outcomes.get(item.from_node or "") or NodeOutcome("", "pending")).outputs
                if item.from_output not in produced:
                    raise ValidationError(
                        f"Node {node.id} needs {item.from_node}.{item.from_output}, which was not produced")
                path = resolve_within(self.workspace.root, produced[item.from_output])
            if not path.exists():
                raise ValidationError(f"Input {item.name} does not exist: {path.name}")
            resolved[item.name] = path
        return resolved

    # ----------------------------------------------------------------- cache

    def _cache_key(self, node: WorkflowNode, adapter: ToolAdapter, inputs: dict[str, Path]) -> str:
        return content_hash({
            "tool": node.tool,
            "tool_version": adapter.version(),
            "code_revision": self.code_revision,
            "inputs": {name: digest_of(path) for name, path in sorted(inputs.items())},
            "params": node.params,
            "environment": node.environment,
        })

    def _reuse(self, workflow_id: str, node: WorkflowNode, cache_key: str) -> dict[str, str] | None:
        if not node.cache:
            return None
        row = self.registry.db.one(
            "SELECT outputs FROM workflow_cache WHERE workflow_id = ? AND node_id = ? AND cache_key = ?",
            (workflow_id, node.id, cache_key),
        )
        if row is None:
            return None
        recorded = json.loads(row["outputs"])
        for entry in recorded.values():
            path = self.workspace.root / entry["path"]
            if not path.exists() or sha256_file(path) != entry["sha256"]:
                return None
        return {name: entry["path"] for name, entry in recorded.items()}

    def _store_cache(self, workflow_id: str, node_id: str, cache_key: str,
                     outputs: dict[str, Path], limitations: list[str]) -> None:
        payload = {
            name: {"path": self.workspace.relative(path), "sha256": digest_of(path)}
            for name, path in outputs.items()
        }
        self.registry.db.execute(
            "INSERT INTO workflow_cache (workflow_id, node_id, cache_key, outputs, limitations, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT (workflow_id, node_id, cache_key) DO UPDATE SET "
            "outputs = excluded.outputs, limitations = excluded.limitations, created_at = excluded.created_at",
            (workflow_id, node_id, cache_key, json.dumps(payload, ensure_ascii=False),
             json.dumps(limitations, ensure_ascii=False), utc_now()),
        )

    # --------------------------------------------------------------- review

    def _register_for_review(self, node: WorkflowNode, outputs: dict[str, str],
                             actor: str, run_id: str) -> str:
        artifact_id = f"art-{run_id}-{node.id}"[:60]
        self.registry.create("artifact", {
            "id": artifact_id,
            "project_id": None,
            "title": node.title or f"{node.id} outputs",
            "created_by": actor,
            "artifact_type": "workflow-node-output",
            "limitations": [],
        }, actor)
        self.registry.register_files(artifact_id, [(path, "output") for path in outputs.values()], actor)
        self.gate.record_generation(artifact_id, actor)
        self.gate.record_machine_check(
            artifact_id,
            {"scope": "workflow node produced its declared outputs", "node": node.id,
             "requires_review": True},
            "passed", actor,
        )
        return artifact_id

    # ---------------------------------------------------------------- record

    def _record(self, run_id: str, workflow_id: str, outcome: NodeOutcome) -> None:
        self.registry.db.execute(
            "INSERT INTO workflow_nodes (run_id, workflow_id, node_id, status, cache_key, outputs, "
            "log, attempts, artifact_id, recorded_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (run_id, workflow_id, outcome.node_id, outcome.status, outcome.cache_key,
             json.dumps(outcome.outputs, ensure_ascii=False), outcome.log, outcome.attempts,
             outcome.artifact_id, utc_now()),
        )

    @staticmethod
    def _overall(outcomes: dict[str, NodeOutcome]) -> str:
        statuses = {outcome.status for outcome in outcomes.values()}
        if "cancelled" in statuses:
            return "cancelled"
        if "failed" in statuses:
            return "failed"
        if "awaiting_review" in statuses:
            return "awaiting_review"
        if "blocked" in statuses:
            return "partial"
        return "succeeded"

