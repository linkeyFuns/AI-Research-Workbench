"""Object registry: versioning, file index, relations and audit trail."""

from __future__ import annotations

import pytest

from research_workbench.errors import NotFound, ValidationError


def test_create_assigns_a_content_hash_and_records_an_event(registry, project):
    assert project.content_hash and len(project.content_hash) == 64
    events = registry.events(project.id)
    assert [item["action"] for item in events] == ["create"]
    assert events[0]["actor"] == "tester"


def test_duplicate_ids_are_rejected(registry, project):
    with pytest.raises(ValidationError):
        registry.create("project", {"id": project.id, "title": "Again",
                                    "created_by": "tester", "limitations": []}, "tester")


def test_update_bumps_version_and_keeps_the_previous_one(registry, project):
    updated = registry.update(project.id, {"title": "Renamed"}, "tester")
    assert updated.version == 2
    assert updated.content_hash != project.content_hash
    assert [item["version"] for item in registry.versions(project.id)] == [1, 2]
    assert registry.version_payload(project.id, 1).title == project.title


def test_update_without_any_change_is_rejected(registry, project):
    with pytest.raises(ValidationError):
        registry.update(project.id, {"title": project.title}, "tester")


def test_protected_fields_cannot_be_set_directly(registry, project):
    for field in ("id", "kind", "version", "content_hash"):
        with pytest.raises(ValidationError):
            registry.update(project.id, {field: "x"}, "tester")


def test_missing_object_raises_not_found(registry):
    with pytest.raises(NotFound):
        registry.get("does-not-exist")


def test_registering_files_records_digests_and_indexes_them(registry, workspace):
    dataset = registry.create("dataset", {
        "id": "ds-1", "title": "Data", "created_by": "tester", "limitations": [],
    }, "tester")
    path = workspace.directory("datasets_raw") / "raw.csv"
    path.write_text("a,b\n1,2\n", encoding="utf-8", newline="\n")
    references = registry.register_files(dataset.id, [("datasets/raw/raw.csv", "raw")], "tester")
    assert references[0].sha256 and references[0].size_bytes == 8
    assert registry.registered_files(dataset.id)[0].path == "datasets/raw/raw.csv"
    assert registry.db.one("SELECT COUNT(*) AS n FROM files")["n"] == 1


def test_file_index_can_be_rebuilt_from_payloads(registry, workspace):
    dataset = registry.create("dataset", {
        "id": "ds-1", "title": "Data", "created_by": "tester", "limitations": [],
    }, "tester")
    path = workspace.directory("datasets_raw") / "raw.csv"
    path.write_text("a,b\n1,2\n", encoding="utf-8")
    registry.register_files(dataset.id, [("datasets/raw/raw.csv", "raw")], "tester")
    registry.db.execute("DELETE FROM files")
    assert registry.reindex_files() == 1
    assert registry.db.one("SELECT COUNT(*) AS n FROM files")["n"] == 1


def test_relations_and_trace_walk_both_directions(registry, project):
    dataset = registry.create("dataset", {
        "id": "ds-1", "project_id": project.id, "title": "Data",
        "created_by": "tester", "limitations": [],
    }, "tester")
    artifact = registry.create("artifact", {
        "id": "art-1", "project_id": project.id, "title": "Figure",
        "artifact_type": "figure", "created_by": "tester", "limitations": [],
    }, "tester")
    registry.link(dataset.id, artifact.id, "derived_from", "tester")
    trace = registry.trace(artifact.id)
    assert [item["id"] for item in trace["upstream"]] == [dataset.id]
    assert [item["id"] for item in registry.trace(dataset.id)["downstream"]] == [artifact.id]


def test_unknown_relation_is_rejected(registry, project):
    dataset = registry.create("dataset", {
        "id": "ds-1", "title": "Data", "created_by": "tester", "limitations": [],
    }, "tester")
    with pytest.raises(ValidationError):
        registry.link(dataset.id, project.id, "invented", "tester")


def test_link_to_missing_object_is_rejected(registry, project):
    with pytest.raises(NotFound):
        registry.link(project.id, "ghost", "derived_from", "tester")
