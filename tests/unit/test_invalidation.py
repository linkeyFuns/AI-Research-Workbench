"""Input-change detection and downstream invalidation."""

from __future__ import annotations

from research_workbench.hashing import content_hash
from research_workbench.invalidation import Invalidator
from research_workbench.models import ArtifactState


def build_chain(registry, workspace):
    dataset = registry.create("dataset", {
        "id": "ds-1", "title": "Data", "created_by": "tester", "limitations": [],
    }, "tester")
    raw = workspace.directory("datasets_raw") / "raw.csv"
    raw.write_text("a,b\n1,2\n", encoding="utf-8")
    registry.register_files(dataset.id, [("datasets/raw/raw.csv", "raw")], "tester")
    run = registry.create("run", {
        "id": "run-1", "title": "Processing", "created_by": "tester",
        "tool": "example", "dataset_ids": [dataset.id], "limitations": [],
    }, "tester")
    artifact = registry.create("artifact", {
        "id": "art-1", "title": "Figure", "artifact_type": "figure",
        "created_by": "tester", "run_id": run.id, "limitations": [],
    }, "tester")
    registry.link(dataset.id, run.id, "derived_from", "tester")
    registry.link(run.id, artifact.id, "produced", "tester")
    return dataset, run, artifact


def test_same_filename_with_new_content_is_detected(registry, gate, workspace):
    dataset, _, artifact = build_chain(registry, workspace)
    gate.record_generation(artifact.id, "tester")
    gate.record_machine_check(artifact.id, {"ok": True}, "passed", "tester")
    raw = workspace.directory("datasets_raw") / "raw.csv"
    raw.write_text("a,b\n1,3\n", encoding="utf-8")

    report = Invalidator(registry, gate).check("tester")

    assert [item.object_id for item in report.changes] == [dataset.id]
    assert report.stale == [artifact.id]
    assert registry.get(artifact.id).state is ArtifactState.stale
    assert report.reminders


def test_unchanged_content_produces_no_findings(registry, gate, workspace):
    build_chain(registry, workspace)
    report = Invalidator(registry, gate).check("tester")
    assert report.changes == []
    assert report.stale == []


def test_missing_file_is_reported(registry, gate, workspace):
    dataset, _, _ = build_chain(registry, workspace)
    (workspace.directory("datasets_raw") / "raw.csv").unlink()
    report = Invalidator(registry, gate).check("tester")
    assert any("missing file" in item.detail for item in report.changes)
    assert report.changes[0].object_id == dataset.id


def test_metadata_drift_is_reported(registry, gate, workspace):
    dataset, _, _ = build_chain(registry, workspace)
    registry.db.execute("UPDATE objects SET content_hash = ? WHERE id = ?",
                        ("0" * 64, dataset.id))
    report = Invalidator(registry, gate).check("tester")
    assert any("does not match content" in item.detail for item in report.changes)


def test_affected_walks_only_propagating_relations(registry, gate, workspace):
    dataset, run, artifact = build_chain(registry, workspace)
    review = registry.create("review", {
        "id": "rev-1", "title": "Review", "created_by": "tester", "limitations": [],
        "target_id": artifact.id, "target_version": artifact.version,
        "target_content_hash": artifact.content_hash, "reviewer": "tester",
        "purpose_and_scope": "scope", "target_standard_and_version": "std",
        "dimensions": {name: {"status": "pass", "evidence": "e"} for name in (
            "scientific_correctness", "academic_compliance", "visual_communication",
            "editability", "reproducibility", "research_integrity")},
        "overall": "pass",
    }, "tester")
    registry.link(review.id, artifact.id, "reviewed", "tester")
    affected = {obj.id for obj in Invalidator(registry, gate).affected(dataset.id)}
    assert affected == {run.id, artifact.id}


def test_content_hash_changes_when_units_change(registry, workspace):
    dataset, _, _ = build_chain(registry, workspace)
    before = content_hash(registry.get(dataset.id).hashable_payload())
    registry.update(dataset.id, {"units": {"a": "nm"}}, "tester")
    assert content_hash(registry.get(dataset.id).hashable_payload()) != before
