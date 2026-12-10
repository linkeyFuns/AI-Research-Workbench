"""SQLite index for research objects, files, relations, approvals and audit events.

Large raw data, images, PDFs and model files stay on the file system; this
database only holds the structured index and the relations between objects.
"""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .errors import StorageError

MIGRATIONS: tuple[tuple[int, str], ...] = (
    (
        1,
        """
        CREATE TABLE objects (
            id            TEXT PRIMARY KEY,
            kind          TEXT NOT NULL,
            schema_version INTEGER NOT NULL,
            version       INTEGER NOT NULL,
            project_id    TEXT,
            status        TEXT NOT NULL,
            state         TEXT,
            content_hash  TEXT,
            created_at    TEXT NOT NULL,
            updated_at    TEXT NOT NULL,
            payload       TEXT NOT NULL
        );
        CREATE INDEX objects_kind ON objects (kind);
        CREATE INDEX objects_project ON objects (project_id);

        CREATE TABLE object_versions (
            object_id    TEXT NOT NULL REFERENCES objects (id) ON DELETE CASCADE,
            version      INTEGER NOT NULL,
            content_hash TEXT NOT NULL,
            recorded_at  TEXT NOT NULL,
            payload      TEXT NOT NULL,
            PRIMARY KEY (object_id, version)
        );

        CREATE TABLE files (
            object_id  TEXT NOT NULL REFERENCES objects (id) ON DELETE CASCADE,
            path       TEXT NOT NULL,
            sha256     TEXT NOT NULL,
            size_bytes INTEGER NOT NULL,
            role       TEXT NOT NULL,
            PRIMARY KEY (object_id, path)
        );

        CREATE TABLE edges (
            src_id   TEXT NOT NULL REFERENCES objects (id) ON DELETE CASCADE,
            dst_id   TEXT NOT NULL REFERENCES objects (id) ON DELETE CASCADE,
            relation TEXT NOT NULL,
            PRIMARY KEY (src_id, dst_id, relation)
        );
        CREATE INDEX edges_dst ON edges (dst_id);

        CREATE TABLE machine_checks (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            object_id           TEXT NOT NULL REFERENCES objects (id) ON DELETE CASCADE,
            object_version      INTEGER NOT NULL,
            object_content_hash TEXT NOT NULL,
            checked_at          TEXT NOT NULL,
            checker             TEXT NOT NULL,
            result              TEXT NOT NULL,
            checks              TEXT NOT NULL,
            superseded_at       TEXT
        );
        CREATE INDEX machine_checks_object ON machine_checks (object_id);

        CREATE TABLE approvals (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            object_id           TEXT NOT NULL REFERENCES objects (id) ON DELETE CASCADE,
            object_version      INTEGER NOT NULL,
            object_content_hash TEXT NOT NULL,
            reviewer            TEXT NOT NULL,
            reviewed_at         TEXT NOT NULL,
            scope               TEXT NOT NULL,
            input_digest        TEXT NOT NULL,
            standard            TEXT NOT NULL,
            evidence            TEXT NOT NULL,
            unresolved          TEXT NOT NULL,
            decision            TEXT NOT NULL,
            superseded_at       TEXT
        );
        CREATE INDEX approvals_object ON approvals (object_id);

        CREATE TABLE events (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            at        TEXT NOT NULL,
            actor     TEXT NOT NULL,
            action    TEXT NOT NULL,
            object_id TEXT,
            detail    TEXT NOT NULL
        );
        CREATE INDEX events_object ON events (object_id);
        """,
    ),
    (
        2,
        """
        CREATE TABLE workflow_nodes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id      TEXT NOT NULL REFERENCES objects (id) ON DELETE CASCADE,
            workflow_id TEXT NOT NULL,
            node_id     TEXT NOT NULL,
            status      TEXT NOT NULL,
            cache_key   TEXT,
            outputs     TEXT NOT NULL,
            log         TEXT NOT NULL,
            attempts    INTEGER NOT NULL,
            artifact_id TEXT,
            recorded_at TEXT NOT NULL
        );
        CREATE INDEX workflow_nodes_run ON workflow_nodes (run_id);

        CREATE TABLE workflow_cache (
            workflow_id TEXT NOT NULL,
            node_id     TEXT NOT NULL,
            cache_key   TEXT NOT NULL,
            outputs     TEXT NOT NULL,
            limitations TEXT NOT NULL,
            created_at  TEXT NOT NULL,
            PRIMARY KEY (workflow_id, node_id, cache_key)
        );
        """,
    ),
)


class Database:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path, isolation_level=None)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute("PRAGMA journal_mode = WAL")
        self.connection.execute("PRAGMA busy_timeout = 5000")
        self.migrate()

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "Database":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def migrate(self) -> None:
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations ("
            "version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL)"
        )
        applied = {row["version"] for row in self.connection.execute("SELECT version FROM schema_migrations")}
        for version, script in MIGRATIONS:
            if version in applied:
                continue
            with self.transaction():
                # executescript would commit the surrounding transaction, so the
                # migration statements are issued one by one instead.
                for statement in _split_statements(script):
                    self.connection.execute(statement)
                self.connection.execute(
                    "INSERT INTO schema_migrations (version, applied_at) VALUES (?, datetime('now'))",
                    (version,),
                )

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        self.connection.execute("BEGIN IMMEDIATE")
        try:
            yield self.connection
        except BaseException:
            self.connection.execute("ROLLBACK")
            raise
        self.connection.execute("COMMIT")

    def execute(self, sql: str, parameters: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        return list(self.connection.execute(sql, parameters))

    def one(self, sql: str, parameters: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        rows = self.execute(sql, parameters)
        return rows[0] if rows else None

    def backup_to(self, destination: Path) -> Path:
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            raise StorageError(f"Backup target already exists: {destination}")
        target = sqlite3.connect(destination)
        try:
            self.connection.backup(target)
        finally:
            target.close()
        return destination

    def export_json(self) -> dict[str, Any]:
        """Readable export of every table, for archival and diffing."""
        tables = ("objects", "object_versions", "files", "edges", "machine_checks", "approvals", "events")
        return {
            "schema_migrations": [dict(row) for row in self.execute("SELECT * FROM schema_migrations ORDER BY version")],
            **{table: [dict(row) for row in self.execute(f"SELECT * FROM {table}")] for table in tables},
        }

    def integrity_check(self) -> list[str]:
        return [row[0] for row in self.execute("PRAGMA integrity_check")]


def _split_statements(script: str) -> Iterator[str]:
    buffer = ""
    for line in script.splitlines(keepends=True):
        buffer += line
        if sqlite3.complete_statement(buffer):
            yield buffer
            buffer = ""
    if buffer.strip():
        yield buffer


def open_database(path: Path) -> Database:
    return Database(path)


def dumps(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True)
