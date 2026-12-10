"""Read-only adapter for a local Zotero library.

Zotero stays the reference manager; this adapter only reads it. The database is
opened read-only, so nothing here can alter the user's library.

The queries follow Zotero's published schema (``items``, ``itemTypes``,
``itemData``, ``itemDataValues``, ``fields``, ``creators``, ``itemCreators``,
``creatorTypes``, ``collections``, ``collectionItems``, ``tags``,
``itemTags``). A library whose schema differs is reported as unsupported rather
than guessed at.
"""

from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .errors import NotFound, ValidationError

DEFAULT_DATA_DIR = Path.home() / "Zotero"
LIBRARY_FILE = "zotero.sqlite"

# Fields this adapter reads; anything else in the library is left alone.
WANTED_FIELDS = (
    "title", "DOI", "date", "publicationTitle", "bookTitle", "proceedingsTitle",
    "volume", "issue", "pages", "publisher", "place", "url", "abstractNote",
    "shortTitle", "language", "extra",
)

ITEM_TYPE_NAMES = {
    "journalArticle": "期刊论文",
    "book": "图书",
    "bookSection": "图书章节",
    "conferencePaper": "会议论文",
    "thesis": "学位论文",
    "report": "报告",
    "preprint": "预印本",
    "webpage": "网页",
    "standard": "标准",
    "dataset": "数据集",
}


@dataclass
class ZoteroItem:
    key: str
    item_type: str
    fields: dict[str, str] = field(default_factory=dict)
    creators: list[str] = field(default_factory=list)
    collections: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)

    @property
    def title(self) -> str:
        return self.fields.get("title", "").strip()

    @property
    def doi(self) -> str | None:
        value = self.fields.get("DOI", "").strip()
        return value or None

    @property
    def url(self) -> str | None:
        value = self.fields.get("url", "").strip()
        return value or None

    @property
    def year(self) -> str | None:
        value = self.fields.get("date", "").strip()
        return value[:4] if len(value) >= 4 and value[:4].isdigit() else None

    def as_dict(self) -> dict[str, Any]:
        return {
            "key": self.key, "item_type": self.item_type, "title": self.title,
            "doi": self.doi, "url": self.url, "year": self.year,
            "creators": self.creators, "collections": self.collections,
            "tags": self.tags, "fields": self.fields,
        }


def locate_library(explicit: str | Path | None = None) -> Path:
    """Find ``zotero.sqlite`` without hard-coding a personal path."""
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    if os.environ.get("ZOTERO_DATA_DIR"):
        candidates.append(Path(os.environ["ZOTERO_DATA_DIR"]))
    candidates.append(DEFAULT_DATA_DIR)
    for candidate in candidates:
        path = candidate / LIBRARY_FILE if candidate.is_dir() else candidate
        if path.is_file():
            return path.resolve()
    raise NotFound(
        f"No {LIBRARY_FILE} found. Pass --zotero-data or set ZOTERO_DATA_DIR.")


def _connect(path: Path) -> sqlite3.Connection:
    """Open the library read-only so the adapter can never modify it."""
    uri = f"file:{path.as_posix()}?mode=ro"
    try:
        connection = sqlite3.connect(uri, uri=True)
    except sqlite3.Error as exc:
        raise ValidationError(f"Cannot open the Zotero library read-only: {exc}") from None
    connection.row_factory = sqlite3.Row
    return connection


REQUIRED_TABLES = {"items", "itemTypes", "itemData", "itemDataValues", "fields",
                   "creators", "itemCreators", "creatorTypes"}


def read_items(path: Path, collection: str | None = None) -> list[ZoteroItem]:
    """Read library items, optionally restricted to one collection by name."""
    connection = _connect(path)
    try:
        present = {row["name"] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'")}
        missing = REQUIRED_TABLES - present
        if missing:
            raise ValidationError(
                "This file does not look like a Zotero library; missing tables: "
                + ", ".join(sorted(missing)))
        return _query(connection, collection)
    finally:
        connection.close()


def _query(connection: sqlite3.Connection, collection: str | None) -> list[ZoteroItem]:
    rows = connection.execute(
        "SELECT i.itemID, i.key, it.typeName FROM items i "
        "JOIN itemTypes it ON it.typeID = i.itemTypeID "
        "ORDER BY i.itemID")
    items: dict[int, ZoteroItem] = {}
    for row in rows:
        items[row["itemID"]] = ZoteroItem(key=row["key"], item_type=row["typeName"])

    placeholders = ",".join("?" for _ in WANTED_FIELDS)
    data = connection.execute(
        f"SELECT d.itemID, f.fieldName, v.value FROM itemData d "
        f"JOIN fields f ON f.fieldID = d.fieldID "
        f"JOIN itemDataValues v ON v.valueID = d.valueID "
        f"WHERE f.fieldName IN ({placeholders})", WANTED_FIELDS)
    for row in data:
        item = items.get(row["itemID"])
        if item is not None:
            item.fields[row["fieldName"]] = row["value"]

    creators = connection.execute(
        "SELECT ic.itemID, c.firstName, c.lastName, ct.creatorType "
        "FROM itemCreators ic JOIN creators c ON c.creatorID = ic.creatorID "
        "JOIN creatorTypes ct ON ct.creatorTypeID = ic.creatorTypeID "
        "ORDER BY ic.itemID, ic.orderIndex")
    for row in creators:
        item = items.get(row["itemID"])
        if item is None:
            continue
        name = " ".join(part for part in (row["firstName"], row["lastName"]) if part).strip()
        if name:
            item.creators.append(name)

    try:
        collections = connection.execute(
            "SELECT ci.itemID, col.collectionName FROM collectionItems ci "
            "JOIN collections col ON col.collectionID = ci.collectionID")
        for row in collections:
            item = items.get(row["itemID"])
            if item is not None:
                item.collections.append(row["collectionName"])
        tags = connection.execute(
            "SELECT it.itemID, t.name FROM itemTags it JOIN tags t ON t.tagID = it.tagID")
        for row in tags:
            item = items.get(row["itemID"])
            if item is not None:
                item.tags.append(row["name"])
    except sqlite3.Error:
        # Collections and tags are optional in older libraries.
        pass

    result = [item for item in items.values() if item.title]
    if collection:
        result = [item for item in result if collection in item.collections]
    return result


def to_reference_payload(item: ZoteroItem, reference_id: str, *, read_status: str = "unread",
                         classification: str = "internal") -> dict[str, Any]:
    """Turn a Zotero item into a Reference payload.

    The reading state is not invented: an imported item stays ``unread`` until
    someone records where it was actually read.
    """
    if not item.title:
        raise ValidationError(f"Zotero item {item.key} has no title")
    if not (item.doi or item.url):
        raise ValidationError(
            f"Zotero item {item.key} has neither a DOI nor a URL, so it has no stable identifier")
    description_parts = []
    if item.creators:
        description_parts.append("; ".join(item.creators))
    if item.year:
        description_parts.append(item.year)
    container = (item.fields.get("publicationTitle") or item.fields.get("bookTitle")
                 or item.fields.get("proceedingsTitle"))
    if container:
        description_parts.append(container)
    return {
        "id": reference_id,
        "title": item.title,
        "description": " · ".join(description_parts) or None,
        "created_by": "zotero-import",
        "doi": item.doi,
        "url": item.url,
        "read_status": read_status,
        "classification": classification,
        "limitations": [
            "由 Zotero 条目导入；阅读状态与证据位置须在实际阅读后另行登记。",
        ],
    }


__all__ = ["ZoteroItem", "locate_library", "read_items", "to_reference_payload",
           "DEFAULT_DATA_DIR", "LIBRARY_FILE", "ITEM_TYPE_NAMES"]
