"""Invalidation when inputs, parameters, methods or standards change.

A file name staying the same proves nothing: change detection compares content
digests and recorded object hashes, then walks the dependency graph so every
affected downstream artifact becomes stale and its human review expires.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .gate import Gate
from .hashing import sha256_file
from .models import Artifact, ArtifactState, ResearchObject
from .paths import resolve_within
from .registry import Registry

PROPAGATING_RELATIONS = ("derived_from", "produced", "supports")

RECHECK_REMINDERS = (
    "图注 / caption",
    "单位与量纲 / units",
    "数据来源与授权 / source and licence",
    "科学结论与适用范围 / scientific conclusion and scope",
)


@dataclass
class Change:
    object_id: str
    kind: str
    detail: str

    def as_dict(self) -> dict[str, str]:
        return {"id": self.object_id, "kind": self.kind, "detail": self.detail}


@dataclass
class InvalidationReport:
    changes: list[Change] = field(default_factory=list)
    stale: list[str] = field(default_factory=list)
    reminders: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "changes": [item.as_dict() for item in self.changes],
            "stale_artifacts": sorted(self.stale),
            "recheck": self.reminders,
        }


class Invalidator:
    def __init__(self, registry: Registry, gate: Gate):
        self.registry = registry
        self.gate = gate

    # ------------------------------------------------------------- detection

    def detect_file_changes(self) -> list[Change]:
        """Compare every registered file digest with the file on disk."""
        changes: list[Change] = []
        for obj in self.registry.list():
            for reference in getattr(obj, "files", []):
                try:
                    path = resolve_within(self.registry.workspace.root, reference.path)
                except Exception:
                    changes.append(Change(obj.id, obj.kind, f"unreadable path: {reference.path}"))
                    continue
                if not path.is_file():
                    changes.append(Change(obj.id, obj.kind, f"missing file: {reference.path}"))
                    continue
                actual = sha256_file(path)
                if actual != reference.sha256:
                    changes.append(Change(
                        obj.id, obj.kind,
                        f"content changed: {reference.path} "
                        f"(recorded {reference.sha256[:12]}…, found {actual[:12]}…)",
                    ))
        return changes

    def detect_metadata_changes(self) -> list[Change]:
        """Compare the indexed content hash with the hash recomputed from the payload."""
        from .hashing import content_hash

        changes: list[Change] = []
        for row in self.registry.db.execute("SELECT id, kind, content_hash FROM objects"):
            obj = self.registry.get(row["id"])
            expected = content_hash(obj.hashable_payload())
            if row["content_hash"] != expected:
                changes.append(Change(
                    obj.id, obj.kind,
                    f"indexed hash {str(row['content_hash'])[:12]}… does not match content {expected[:12]}…",
                ))
        return changes

    # ----------------------------------------------------------- propagation

    def affected(self, object_id: str) -> list[ResearchObject]:
        """Every object downstream of ``object_id`` through propagating edges."""
        seen: set[str] = {object_id}
        frontier = [object_id]
        result: list[ResearchObject] = []
        while frontier:
            current = frontier.pop()
            for edge in self.registry.downstream(current):
                if edge["relation"] not in PROPAGATING_RELATIONS or edge["id"] in seen:
                    continue
                seen.add(edge["id"])
                obj = self.registry.get(edge["id"])
                result.append(obj)
                frontier.append(obj.id)
        return result

    def invalidate(self, object_id: str, reason: str, actor: str) -> list[str]:
        """Mark downstream artifacts stale and expire their approvals."""
        self.registry.get(object_id)
        marked: list[str] = []
        for obj in self.affected(object_id):
            if isinstance(obj, Artifact) and obj.state not in {ArtifactState.stale, ArtifactState.superseded}:
                self.gate.mark_stale(obj.id, f"upstream change in {object_id}: {reason}", actor)
                marked.append(obj.id)
            else:
                self.registry.record_event(actor, "invalidate", obj.id, f"upstream change in {object_id}: {reason}")
        return marked

    # ------------------------------------------------------------------ scan

    def check(self, actor: str) -> InvalidationReport:
        """Detect changes and invalidate what depends on them."""
        report = InvalidationReport()
        report.changes = self.detect_file_changes() + self.detect_metadata_changes()
        touched: dict[str, str] = {}
        for change in report.changes:
            touched.setdefault(change.object_id, change.detail)
        for object_id, detail in touched.items():
            report.stale.extend(self.invalidate(object_id, detail, actor))
        if report.stale:
            report.reminders = list(RECHECK_REMINDERS)
        return report
