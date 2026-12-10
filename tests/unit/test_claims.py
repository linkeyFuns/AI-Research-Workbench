"""Claims and references: evidence must be readable before a claim is accepted."""

from __future__ import annotations

import pytest

from research_workbench.claims import evidence, problems, review_claim
from research_workbench.errors import GateError, ValidationError
from research_workbench.models import ClaimStatus, ReadStatus


def make_reference(registry, reference_id="ref-1", **overrides):
    payload = {"id": reference_id, "title": "Paper", "created_by": "tester",
               "doi": "10.1000/xyz", "limitations": []}
    payload.update(overrides)
    return registry.create("reference", payload, "tester")


def make_claim(registry, claim_id="cl-1", **overrides):
    payload = {"id": claim_id, "title": "Claim", "created_by": "tester",
               "statement": "X raises Y", "limitations": []}
    payload.update(overrides)
    return registry.create("claim", payload, "tester")


def test_reference_needs_a_stable_identifier(registry):
    with pytest.raises(ValidationError):
        registry.create("reference", {"id": "ref-x", "title": "P", "created_by": "t",
                                      "limitations": []}, "t")


def test_verified_reference_needs_reader_time_and_locator(registry):
    with pytest.raises(ValidationError) as error:
        make_reference(registry, read_status="verified")
    assert "matching a title or abstract is not verification" in str(error.value)


def test_read_reference_needs_a_locator(registry):
    with pytest.raises(ValidationError):
        make_reference(registry, read_status="read")


def test_claim_without_evidence_cannot_be_accepted(registry):
    claim = make_claim(registry)
    assert "no supporting evidence" in problems(registry, claim.id)[0]
    with pytest.raises(GateError):
        review_claim(registry, claim.id, "reviewer", "accepted", "looked", "actor")


def test_unread_reference_blocks_acceptance(registry):
    claim = make_claim(registry)
    reference = make_reference(registry)
    registry.link(reference.id, claim.id, "supports", "tester")
    found = problems(registry, claim.id)
    assert any("has not been read" in item for item in found)
    with pytest.raises(GateError):
        review_claim(registry, claim.id, "reviewer", "accepted", "looked", "actor")


def test_reference_without_locator_blocks_acceptance(registry):
    claim = make_claim(registry)
    reference = make_reference(registry)
    registry.link(reference.id, claim.id, "supports", "tester")
    found = problems(registry, claim.id)
    assert any("records no page, section, figure or table" in item for item in found)


def test_claim_with_readable_evidence_can_be_accepted(registry):
    claim = make_claim(registry)
    reference = make_reference(registry, read_status="read", locator="Table 1")
    registry.link(reference.id, claim.id, "supports", "tester")
    assert problems(registry, claim.id) == []
    accepted = review_claim(registry, claim.id, "reviewer", "accepted",
                            "read Table 1 and the Methods section", "actor")
    assert accepted.claim_status is ClaimStatus.accepted
    assert registry.upstream(claim.id)


def test_contradicting_evidence_needs_a_rationale(registry):
    claim = make_claim(registry)
    good = make_reference(registry, "ref-good", read_status="read", locator="p.3")
    bad = make_reference(registry, "ref-bad", read_status="read", locator="p.9")
    registry.link(good.id, claim.id, "supports", "tester")
    registry.link(bad.id, claim.id, "contradicts", "tester")
    assert evidence(registry, claim.id)["contradicting"]
    with pytest.raises(GateError) as error:
        review_claim(registry, claim.id, "reviewer", "accepted", "looked", "actor")
    assert "rationale" in str(error.value)
    accepted = review_claim(registry, claim.id, "reviewer", "accepted", "looked", "actor",
                            rationale="the contradicting result used a different pressure range")
    assert accepted.claim_status is ClaimStatus.accepted


def test_evidence_reports_reference_reading_state(registry):
    claim = make_claim(registry)
    reference = make_reference(registry, read_status="verified", read_by="reviewer",
                               read_at="2026-12-10", locator="Figure 2",
                               evidence_kind="quote")
    registry.link(reference.id, claim.id, "supports", "tester")
    chain = evidence(registry, claim.id)
    assert chain["supporting"][0]["read_status"] == ReadStatus.verified.value
    assert chain["supporting"][0]["locator"] == "Figure 2"
    assert chain["supporting"][0]["evidence_kind"] == "quote"


def test_unknown_decision_is_rejected(registry):
    claim = make_claim(registry)
    with pytest.raises(ValidationError):
        review_claim(registry, claim.id, "reviewer", "approved", "looked", "actor")


def test_decision_needs_a_reviewer_and_evidence(registry):
    claim = make_claim(registry)
    with pytest.raises(ValidationError):
        review_claim(registry, claim.id, "  ", "withdrawn", "looked", "actor")
    with pytest.raises(ValidationError):
        review_claim(registry, claim.id, "reviewer", "withdrawn", "  ", "actor")


def test_claim_can_be_contested_without_blocking_problems(registry):
    claim = make_claim(registry)
    contested = review_claim(registry, claim.id, "reviewer", "contested",
                             "the data do not separate the two mechanisms", "actor")
    assert contested.claim_status is ClaimStatus.contested


def test_release_blocks_on_an_unaccepted_claim_dependency(registry, gate):
    from research_workbench.errors import GateError as ReleaseBlocked

    claim = make_claim(registry)
    artifact = registry.create("artifact", {
        "id": "art-claim", "title": "Figure", "artifact_type": "figure",
        "created_by": "tester", "standard_id": "PSST", "dependencies": [claim.id],
        "limitations": [],
    }, "tester")
    gate.record_generation(artifact.id, "tester")
    gate.record_machine_check(artifact.id, {"x": 1}, "passed", "tester")
    review = {
        "id": "rev-art-claim", "title": "Review", "created_by": "reviewer", "limitations": [],
        "target_id": artifact.id, "target_version": artifact.version,
        "target_content_hash": registry.get(artifact.id).content_hash,
        "reviewer": "reviewer", "purpose_and_scope": "scope",
        "target_standard_and_version": "PSST",
        "dimensions": {name: {"status": "pass", "evidence": "checked"} for name in (
            "scientific_correctness", "academic_compliance", "visual_communication",
            "editability", "reproducibility", "research_integrity")},
        "overall": "pass",
    }
    gate.record_human_review(review, "reviewer")
    gate.approve(artifact.id, reviewer="r", scope="s", standard="PSST", evidence="e",
                 unresolved=[], decision="approved", actor="r")
    with pytest.raises(ReleaseBlocked) as error:
        gate.release(artifact.id, "r")
    assert "not accepted" in str(error.value)
