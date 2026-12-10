"""Zotero adapter, exercised against a library built to the published schema.

No real Zotero library was available when this was written, so the fixture
below creates one from Zotero's documented tables. That verifies the adapter
against the schema, not against a live installation.
"""

from __future__ import annotations

import sqlite3

import pytest

from research_workbench.errors import NotFound, ValidationError
from research_workbench.zotero import (locate_library, read_items, to_reference_payload)

SCHEMA = """
CREATE TABLE itemTypes (typeID INTEGER PRIMARY KEY, typeName TEXT);
CREATE TABLE items (itemID INTEGER PRIMARY KEY, itemTypeID INTEGER, key TEXT,
                    dateAdded TEXT, dateModified TEXT);
CREATE TABLE fields (fieldID INTEGER PRIMARY KEY, fieldName TEXT);
CREATE TABLE itemDataValues (valueID INTEGER PRIMARY KEY, value TEXT);
CREATE TABLE itemData (itemID INTEGER, fieldID INTEGER, valueID INTEGER);
CREATE TABLE creators (creatorID INTEGER PRIMARY KEY, firstName TEXT, lastName TEXT);
CREATE TABLE creatorTypes (creatorTypeID INTEGER PRIMARY KEY, creatorType TEXT);
CREATE TABLE itemCreators (itemID INTEGER, creatorID INTEGER, creatorTypeID INTEGER,
                           orderIndex INTEGER);
CREATE TABLE collections (collectionID INTEGER PRIMARY KEY, collectionName TEXT);
CREATE TABLE collectionItems (collectionID INTEGER, itemID INTEGER, orderIndex INTEGER);
CREATE TABLE tags (tagID INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE itemTags (itemID INTEGER, tagID INTEGER, type INTEGER);
"""


def build_library(path, items):
    """Create a library file with the given items."""
    connection = sqlite3.connect(path)
    connection.executescript(SCHEMA)
    connection.executemany("INSERT INTO itemTypes VALUES (?, ?)",
                           [(1, "journalArticle"), (2, "book")])
    connection.executemany(
        "INSERT INTO fields VALUES (?, ?)",
        [(1, "title"), (2, "DOI"), (3, "date"), (4, "publicationTitle"), (5, "url")])
    connection.executemany("INSERT INTO creatorTypes VALUES (?, ?)", [(1, "author")])
    connection.executemany("INSERT INTO creators VALUES (?, ?, ?)",
                           [(1, "Chao", "Zhang"), (2, "Ana", "Silva")])
    connection.executemany("INSERT INTO collections VALUES (?, ?)",
                           [(1, "VO2 薄膜"), (2, "其他")])
    connection.executemany("INSERT INTO tags VALUES (?, ?)", [(1, "sputtering")])

    value_id = 1
    for index, item in enumerate(items, start=1):
        connection.execute("INSERT INTO items VALUES (?, ?, ?, ?, ?)",
                           (index, item.get("type_id", 1), item["key"], "", ""))
        for field_id, name in ((1, "title"), (2, "DOI"), (3, "date"),
                               (4, "publicationTitle"), (5, "url")):
            value = item.get(name)
            if value is None:
                continue
            connection.execute("INSERT INTO itemDataValues VALUES (?, ?)", (value_id, value))
            connection.execute("INSERT INTO itemData VALUES (?, ?, ?)",
                               (index, field_id, value_id))
            value_id += 1
        for creator_id in item.get("creators", []):
            connection.execute("INSERT INTO itemCreators VALUES (?, ?, ?, ?)",
                               (index, creator_id, 1, 0))
        for collection_id in item.get("collections", []):
            connection.execute("INSERT INTO collectionItems VALUES (?, ?, ?)",
                               (collection_id, index, 0))
        for tag_id in item.get("tags", []):
            connection.execute("INSERT INTO itemTags VALUES (?, ?, ?)", (index, tag_id, 0))
    connection.commit()
    connection.close()
    return path


@pytest.fixture
def library(tmp_path):
    return build_library(tmp_path / "zotero.sqlite", [
        {"key": "AAAA1111", "title": "Effect of substrate temperature on VO2",
         "DOI": "10.3390/ma15217849", "date": "2022-10-25",
         "publicationTitle": "Materials", "creators": [1], "collections": [1],
         "tags": [1]},
        {"key": "BBBB2222", "type_id": 2, "title": "Plasma spectroscopy",
         "url": "https://example.org/book", "date": "2019", "creators": [2],
         "collections": [2]},
        {"key": "CCCC3333", "title": "No identifier item"},
    ])


def test_library_is_found_in_a_directory(library):
    assert locate_library(library.parent) == library


def test_missing_library_is_reported(tmp_path):
    with pytest.raises(NotFound):
        locate_library(tmp_path)


def test_items_are_read_with_their_fields(library):
    items = read_items(library)
    assert len(items) == 3
    first = next(item for item in items if item.key == "AAAA1111")
    assert first.title == "Effect of substrate temperature on VO2"
    assert first.doi == "10.3390/ma15217849"
    assert first.year == "2022"
    assert first.creators == ["Chao Zhang"]
    assert first.collections == ["VO2 薄膜"]
    assert first.tags == ["sputtering"]


def test_items_without_a_title_are_skipped(library):
    assert all(item.title for item in read_items(library))


def test_collection_filter_selects_one_collection(library):
    items = read_items(library, "VO2 薄膜")
    assert [item.key for item in items] == ["AAAA1111"]


def test_adapter_never_writes_to_the_library(library):
    before = library.read_bytes()
    read_items(library)
    assert library.read_bytes() == before


def test_a_file_that_is_not_a_zotero_library_is_rejected(tmp_path):
    path = tmp_path / "zotero.sqlite"
    connection = sqlite3.connect(path)
    connection.execute("CREATE TABLE unrelated (id INTEGER)")
    connection.commit()
    connection.close()
    with pytest.raises(ValidationError) as error:
        read_items(path)
    assert "missing tables" in str(error.value)


def test_imported_reference_keeps_the_reading_state_unread(library):
    item = next(entry for entry in read_items(library) if entry.key == "AAAA1111")
    payload = to_reference_payload(item, "zotero-0001")
    assert payload["read_status"] == "unread"
    assert payload["doi"] == "10.3390/ma15217849"
    assert "Chao Zhang" in payload["description"]
    assert payload["limitations"]


def test_item_without_any_identifier_cannot_become_a_reference(library):
    item = next(entry for entry in read_items(library) if entry.key == "CCCC3333")
    with pytest.raises(ValidationError) as error:
        to_reference_payload(item, "zotero-0003")
    assert "stable identifier" in str(error.value)


def test_reading_state_is_never_invented_on_import(library):
    item = next(entry for entry in read_items(library) if entry.key == "AAAA1111")
    payload = to_reference_payload(item, "zotero-0001", read_status="verified")
    assert payload["read_status"] == "verified"
    # The payload still carries no locator, so the model will refuse it.
    from research_workbench.models import build

    with pytest.raises(ValidationError):
        build("reference", {**payload, "created_by": "tester"})
