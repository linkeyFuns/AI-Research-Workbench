"""Release gate: state machine, human approval binding and release refusal."""

from __future__ import annotations

import json

import pytest

from research_workbench.errors import GateError, ValidationError
from research_workbench.models import ArtifactState, ReviewDimension, ReviewStatus


def make_artifact(registry, *, standard_id="PSST-2024", artifact_id="art-1"):
    return registry.create("artifact", {
        "id": artifact_id, "title": "Figure", "artifact_type": "figure",
        "created_by": "tester", "standard_id": standard_id, "limitations": [],
    }, "tester")


def review_payload(artifact, *, overall="pass", overrides=None):
    dimensions = {name.value: {"status": "pass", "evidence": "checked against source"}
                  for name in ReviewDimension}
    dimensions.update(overrides or {})
    return {
        "id": f"rev-{artifact.id}",
        "title": "Six-dimension review",
        "created_by": "reviewer",
        "limitations": [],
        "target_id": artifact.id,
        "target_version": artifact.version,
        "target_content_hash": artifact.content_hash,
        "reviewer": "reviewer",
        "purpose_and_scope": "figure and caption",
        "target_standard_and_version": "PSST 2024",
        "dimensions": dimensions,
        "overall": overall,
        "evidence_paths": [],
        "unresolved": [],
    }


def to_human_reviewed(registry, gate, artifact, **kwargs):
    gate.record_generation(artifact.id, "tester")
    gate.record_machine_check(artifact.id, {"svg_size_mm": [89, 60]}, "passed", "tester")
    current = registry.get(artifact.id)
    return gate.record_human_review(review_payload(current, **kwargs), "reviewer")


def test_happy_path_reaches_released(registry, gate):
    artifact = make_artifact(registry)
    to_human_reviewed(registry, gate, artifact)
    assert registry.get(artifact.id).state is ArtifactState.human_reviewed
    gate.approve(artifact.id, reviewer="reviewer", scope="figure", standard="PSST 2024",
                  evidence="review record", unresolved=[], decision="approved", actor="reviewer")
    assert registry.get(artifact.id).state is ArtifactState.approved
    released = gate.release(artifact.id, "reviewer")
    assert released.state is ArtifactState.released


def test_steps_cannot_be_skipped(registry, gate):
    artifact = make_artifact(registry)
    with pytest.raises(GateError):
        gate.record_machine_check(artifact.id, {"x": 1}, "passed", "tester")
    with pytest.raises(GateError):
        gate.approve(artifact.id, reviewer="r", scope="s", standard="std",
                      evidence="e", unresolved=[], decision="approved", actor="r")
    with pytest.raises(GateError):
        gate.release(artifact.id, "tester")


def test_machine_check_findings_send_the_artifact_back(registry, gate):
    artifact = make_artifact(registry)
    gate.record_generation(artifact.id, "tester")
    gate.record_machine_check(artifact.id, {"png_dpi": 72}, "findings", "tester")
    assert registry.get(artifact.id).state is ArtifactState.needs_revision


def test_machine_check_must_record_what_was_checked(registry, gate):
    artifact = make_artifact(registry)
    gate.record_generation(artifact.id, "tester")
    with pytest.raises(ValidationError):
        gate.record_machine_check(artifact.id, {}, "passed", "tester")


def test_review_against_other_content_is_refused(registry, gate):
    artifact = make_artifact(registry)
    gate.record_generation(artifact.id, "tester")
    gate.record_machine_check(artifact.id, {"x": 1}, "passed", "tester")
    current = registry.get(artifact.id)
    payload = review_payload(current)
    payload["target_content_hash"] = "0" * 64
    with pytest.raises(GateError):
        gate.record_human_review(payload, "reviewer")


def test_failed_veto_dimension_blocks_approval(registry, gate):
    artifact = make_artifact(registry)
    to_human_reviewed(registry, gate, artifact, overall="fail", overrides={
        "scientific_correctness": {"status": "fail", "evidence": "axis mislabelled"},
    })
    assert registry.get(artifact.id).state is ArtifactState.rejected
    with pytest.raises(GateError):
        gate.approve(artifact.id, reviewer="r", scope="s", standard="std",
                      evidence="e", unresolved=[], decision="approved", actor="r")


def test_unresolved_items_block_approval(registry, gate):
    artifact = make_artifact(registry)
    to_human_reviewed(registry, gate, artifact)
    with pytest.raises(GateError):
        gate.approve(artifact.id, reviewer="r", scope="s", standard="std", evidence="e",
                      unresolved=["unit not confirmed"], decision="approved", actor="r")


def test_approval_is_bound_to_content_and_expires_on_change(registry, gate):
    artifact = make_artifact(registry)
    to_human_reviewed(registry, gate, artifact)
    gate.approve(artifact.id, reviewer="r", scope="s", standard="std", evidence="e",
                  unresolved=[], decision="approved", actor="r")
    assert gate.current_approval(artifact.id) is not None
    registry.update(artifact.id, {"caption": "changed caption"}, "tester")
    assert gate.current_approval(artifact.id) is None
    with pytest.raises(GateError):
        gate.release(artifact.id, "r")


def test_release_requires_a_bound_standard(registry, gate):
    artifact = make_artifact(registry, standard_id=None)
    to_human_reviewed(registry, gate, artifact)
    gate.approve(artifact.id, reviewer="r", scope="s", standard="std", evidence="e",
                  unresolved=[], decision="approved", actor="r")
    with pytest.raises(GateError):
        gate.release(artifact.id, "r")


def test_editing_the_stored_payload_cannot_create_an_approval(registry, gate):
    """Approval lives in the gate table, not in the object payload."""
    artifact = make_artifact(registry)
    to_human_reviewed(registry, gate, artifact)
    row = registry.db.one("SELECT payload FROM objects WHERE id = ?", (artifact.id,))
    payload = json.loads(row["payload"])
    payload["state"] = "approved"
    registry.db.execute("UPDATE objects SET payload = ?, state = ? WHERE id = ?",
                        (json.dumps(payload, ensure_ascii=False), "approved", artifact.id))
    assert gate.current_approval(artifact.id) is None
    with pytest.raises(GateError):
        gate.release(artifact.id, "attacker")


def test_stale_artifacts_drop_their_approval(registry, gate):
    artifact = make_artifact(registry)
    to_human_reviewed(registry, gate, artifact)
    gate.approve(artifact.id, reviewer="r", scope="s", standard="std", evidence="e",
                  unresolved=[], decision="approved", actor="r")
    gate.mark_stale(artifact.id, "upstream data changed", "tester")
    assert registry.get(artifact.id).state is ArtifactState.stale
    assert gate.current_approval(artifact.id) is None


def test_review_status_is_recorded_separately_from_generation(registry, gate):
    artifact = make_artifact(registry)
    review = to_human_reviewed(registry, gate, artifact)
    assert review.overall is ReviewStatus.passed
    assert gate.latest_machine_check(artifact.id)["result"] == "passed"
    assert registry.get(artifact.id).state is ArtifactState.human_reviewed
