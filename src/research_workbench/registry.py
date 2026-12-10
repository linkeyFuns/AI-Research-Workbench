"""Application services over the SQLite index.

Humans and AI agents call the same functions; every mutation is recorded as an
audit event and every content change produces a new object version.
"""

from __future__ import annotations

import json
from typing import Any, Iterable

from .config import Workspace
from .db import Database
from .errors import NotFound, ValidationError
from .hashing import canonical_json, content_hash, sha256_file
from .models import FileRef, ResearchObject, build, model_for, utc_now
from .paths import resolve_within

RELATIONS = ("derived_from", "produced", "reviewed", "supports", "contradicts", "supersedes",
             "addresses", "tests", "uses", "implements")


class Registry:
    def __init__(self, workspace: Workspace, database: Database):
        self.workspace = workspace
        self.db = database

    # ---------------------------------------------------------------- objects

    def create(self, kind: str, payload: dict[str, Any], actor: str) -> ResearchObject:
        obj = build(kind, {**payload, "kind": kind})
        obj.content_hash = content_hash(obj.hashable_payload())
        if self.db.one("SELECT 1 FROM objects WHERE id = ?", (obj.id,)):
            raise ValidationError(f"Object already exists: {obj.id}")
        with self.db.transaction():
            self._insert(obj)
            self._record_version(obj)
            self._event(actor, "create", obj.id, f"{obj.kind} v{obj.version}")
        return obj

    def get(self, object_id: str) -> ResearchObject:
        row = self.db.one("SELECT * FROM objects WHERE id = ?", (object_id,))
        if row is None:
            raise NotFound(f"No such object: {object_id}")
        return model_for(row["kind"]).model_validate(json.loads(row["payload"]))

    def exists(self, object_id: str) -> bool:
        return self.db.one("SELECT 1 FROM objects WHERE id = ?", (object_id,)) is not None

    def list(self, kind: str | None = None, project_id: str | None = None) -> list[ResearchObject]:
        clauses, parameters = [], []
        if kind:
            clauses.append("kind = ?")
            parameters.append(kind)
        if project_id:
            clauses.append("project_id = ?")
            parameters.append(project_id)
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self.db.execute(f"SELECT * FROM objects{where} ORDER BY id", tuple(parameters))
        return [model_for(row["kind"]).model_validate(json.loads(row["payload"])) for row in rows]

    def update(self, object_id: str, changes: dict[str, Any], actor: str) -> ResearchObject:
        """Apply ``changes`` as a new version; the previous version stays readable.

        A version bump does not always change the content hash: process-only
        changes such as a release-gate transition keep the same hash so that
        approvals bound to the content stay valid.
        """
        current = self.get(object_id)
        payload = current.model_dump(mode="json")
        for field in ("id", "kind", "schema_version", "version", "content_hash", "created_at"):
            if field in changes:
                raise ValidationError(f"Field {field!r} cannot be set directly")
        payload.update(changes)
        payload["version"] = current.version + 1
        payload["updated_at"] = utc_now()
        obj = build(current.kind, payload)
        obj.content_hash = content_hash(obj.hashable_payload())
        if _comparable(obj) == _comparable(current):
            raise ValidationError("Update does not change the object")
        with self.db.transaction():
            self._update(obj)
            self._record_version(obj)
            self._event(actor, "update", obj.id, f"{obj.kind} v{obj.version}")
        return obj

    def versions(self, object_id: str) -> list[dict[str, Any]]:
        rows = self.db.execute(
            "SELECT version, content_hash, recorded_at FROM object_versions "
            "WHERE object_id = ? ORDER BY version",
            (object_id,),
        )
        return [dict(row) for row in rows]

    def version_payload(self, object_id: str, version: int) -> ResearchObject:
        row = self.db.one(
            "SELECT o.kind, v.payload FROM object_versions v JOIN objects o ON o.id = v.object_id "
            "WHERE v.object_id = ? AND v.version = ?",
            (object_id, version),
        )
        if row is None:
            raise NotFound(f"No version {version} of {object_id}")
        return model_for(row["kind"]).model_validate(json.loads(row["payload"]))

    # ------------------------------------------------------------------ files

    def register_file(self, object_id: str, relative: str, role: str, actor: str) -> FileRef:
        return self.register_files(object_id, [(relative, role)], actor)[0]

    def register_files(self, object_id: str, items: list[tuple[str, str]], actor: str) -> list[FileRef]:
        """Record workspace files against an object as one new version."""
        obj = self.get(object_id)
        files = {item.path: item for item in getattr(obj, "files", [])}
        added: list[FileRef] = []
        for relative, role in items:
            path = resolve_within(self.workspace.root, relative)
            if not path.is_file():
                raise NotFound(f"File not found in workspace: {relative}")
            reference = FileRef(
                path=self.workspace.relative(path),
                sha256=sha256_file(path),
                size_bytes=path.stat().st_size,
                role=role,
            )
            files[reference.path] = reference
            added.append(reference)
        if not added:
            return []
        self.update(object_id, {"files": [item.model_dump(mode="json") for item in files.values()]}, actor)
        self.reindex_files()
        return added

    def registered_files(self, object_id: str) -> list[FileRef]:
        obj = self.get(object_id)
        return list(getattr(obj, "files", []))

    def reindex_files(self) -> int:
        """Rebuild the file index from object payloads; returns the row count."""
        rows: list[tuple[str, str, str, int, str]] = []
        for obj in self.list():
            for item in getattr(obj, "files", []):
                rows.append((obj.id, item.path, item.sha256, item.size_bytes, item.role))
        with self.db.transaction():
            self.db.execute("DELETE FROM files")
            for row in rows:
                self.db.execute(
                    "INSERT INTO files (object_id, path, sha256, size_bytes, role) VALUES (?, ?, ?, ?, ?)",
                    row,
                )
        return len(rows)

    # -------------------------------------------------------------- relations

    def link(self, src_id: str, dst_id: str, relation: str, actor: str) -> None:
        if relation not in RELATIONS:
            raise ValidationError(f"Unknown relation {relation!r}; expected one of {', '.join(RELATIONS)}")
        for object_id in (src_id, dst_id):
            if not self.exists(object_id):
                raise NotFound(f"No such object: {object_id}")
        with self.db.transaction():
            self.db.execute(
                "INSERT OR IGNORE INTO edges (src_id, dst_id, relation) VALUES (?, ?, ?)",
                (src_id, dst_id, relation),
            )
            self._event(actor, "link", src_id, f"{relation} -> {dst_id}")

    def upstream(self, object_id: str) -> list[dict[str, str]]:
        rows = self.db.execute(
            "SELECT src_id, relation FROM edges WHERE dst_id = ? ORDER BY src_id", (object_id,)
        )
        return [{"id": row["src_id"], "relation": row["relation"]} for row in rows]

    def downstream(self, object_id: str) -> list[dict[str, str]]:
        rows = self.db.execute(
            "SELECT dst_id, relation FROM edges WHERE src_id = ? ORDER BY dst_id", (object_id,)
        )
        return [{"id": row["dst_id"], "relation": row["relation"]} for row in rows]

    def trace(self, object_id: str) -> dict[str, Any]:
        """Full evidence chain around one object, in both directions."""
        obj = self.get(object_id)
        return {
            "object": {"id": obj.id, "kind": obj.kind, "version": obj.version,
                       "content_hash": obj.content_hash, "status": obj.status.value,
                       "state": getattr(obj, "state", None) and obj.state.value},
            "upstream": self._walk(object_id, self.upstream),
            "downstream": self._walk(object_id, self.downstream),
            "files": [item.model_dump(mode="json") for item in self.registered_files(object_id)],
            "versions": self.versions(object_id),
        }

    def _walk(self, object_id: str, step, depth: int = 8) -> list[dict[str, Any]]:
        seen: set[str] = {object_id}
        frontier = [object_id]
        result: list[dict[str, Any]] = []
        for _ in range(depth):
            next_frontier: list[str] = []
            for current in frontier:
                for edge in step(current):
                    if edge["id"] in seen:
                        continue
                    seen.add(edge["id"])
                    row = self.db.one("SELECT kind, version, content_hash FROM objects WHERE id = ?", (edge["id"],))
                    result.append({
                        "id": edge["id"], "relation": edge["relation"], "from": current,
                        "kind": row["kind"], "version": row["version"], "content_hash": row["content_hash"],
                    })
                    next_frontier.append(edge["id"])
            if not next_frontier:
                break
            frontier = next_frontier
        return result

    # ------------------------------------------------------------------ audit

    def events(self, object_id: str | None = None) -> list[dict[str, Any]]:
        if object_id:
            rows = self.db.execute("SELECT * FROM events WHERE object_id = ? ORDER BY id", (object_id,))
        else:
            rows = self.db.execute("SELECT * FROM events ORDER BY id")
        return [dict(row) for row in rows]

    def record_event(self, actor: str, action: str, object_id: str | None, detail: str) -> None:
        self._event(actor, action, object_id, detail)

    # ---------------------------------------------------------------- helpers

    def _insert(self, obj: ResearchObject) -> None:
        self.db.execute(
            "INSERT INTO objects (id, kind, schema_version, version, project_id, status, state, "
            "content_hash, created_at, updated_at, payload) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (obj.id, obj.kind, obj.schema_version, obj.version, obj.project_id,
             obj.status.value, getattr(obj, "state", None) and obj.state.value,
             obj.content_hash, obj.created_at, obj.updated_at,
             json.dumps(obj.model_dump(mode="json"), ensure_ascii=False, sort_keys=True)),
        )

    def _update(self, obj: ResearchObject) -> None:
        self.db.execute(
            "UPDATE objects SET version = ?, project_id = ?, status = ?, state = ?, content_hash = ?, "
            "updated_at = ?, payload = ? WHERE id = ?",
            (obj.version, obj.project_id, obj.status.value,
             getattr(obj, "state", None) and obj.state.value,
             obj.content_hash, obj.updated_at,
             json.dumps(obj.model_dump(mode="json"), ensure_ascii=False, sort_keys=True), obj.id),
        )

    def _record_version(self, obj: ResearchObject) -> None:
        self.db.execute(
            "INSERT INTO object_versions (object_id, version, content_hash, recorded_at, payload) "
            "VALUES (?, ?, ?, ?, ?)",
            (obj.id, obj.version, obj.content_hash, obj.updated_at,
             json.dumps(obj.model_dump(mode="json"), ensure_ascii=False, sort_keys=True)),
        )

    def _event(self, actor: str, action: str, object_id: str | None, detail: str) -> None:
        self.db.execute(
            "INSERT INTO events (at, actor, action, object_id, detail) VALUES (?, ?, ?, ?, ?)",
            (utc_now(), actor, action, object_id, detail),
        )


def _comparable(obj: ResearchObject) -> str:
    """Everything except the fields an update always rewrites."""
    payload = obj.model_dump(mode="json")
    for volatile in ("version", "updated_at", "content_hash"):
        payload.pop(volatile, None)
    return canonical_json(payload)


def iter_ids(objects: Iterable[ResearchObject]) -> list[str]:
    return [obj.id for obj in objects]
