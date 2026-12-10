"""Domain model contracts: unknown fields, enums and review consistency."""

from __future__ import annotations

import pytest
from pydantic import ValidationError as PydanticValidationError

from research_workbench.errors import ValidationError
from research_workbench.hashing import content_hash
from research_workbench.models import (Artifact, ArtifactState, Review, ReviewDimension,
                                        ReviewStatus, build)


def test_unknown_fields_are_rejected_not_dropped():
    with pytest.raises(ValidationError) as error:
        build("project", {"id": "p1", "title": "T", "created_by": "me",
                          "limitations": [], "unexpected_fact": "value"})
    assert "unexpected_fact" in str(error.value)


def test_scientific_facts_are_not_defaulted():
    with pytest.raises(ValidationError):
        build("experiment", {"id": "e1", "title": "T", "created_by": "me", "limitations": []})


def test_reserved_and_malformed_identifiers_are_rejected():
    for bad in ("CON", "1abc", "has space", "a" * 61):
        with pytest.raises(ValidationError):
            build("project", {"id": bad, "title": "T", "created_by": "me", "limitations": []})


def test_content_hash_ignores_process_state():
    artifact = Artifact(id="a1", title="Figure", created_by="me", artifact_type="figure",
                        limitations=[])
    draft = content_hash(artifact.hashable_payload())
    artifact.state = ArtifactState.released
    artifact.status = "completed"
    assert content_hash(artifact.hashable_payload()) == draft


def test_review_requires_every_dimension():
    dimensions = {
        name: {"status": "pass", "evidence": "checked"}
        for name in ReviewDimension
    }
    del dimensions[ReviewDimension.editability]
    with pytest.raises(PydanticValidationError):
        Review(id="r1", title="Review", created_by="me", limitations=[],
               target_id="a1", target_version=1, target_content_hash="0" * 64,
               reviewer="me", purpose_and_scope="scope", target_standard_and_version="std",
               dimensions=dimensions, overall="pass")


def test_veto_dimension_cannot_be_not_applicable():
    dimensions = {
        name: {"status": "pass", "evidence": "checked"}
        for name in ReviewDimension
    }
    dimensions[ReviewDimension.scientific_correctness] = {
        "status": "not_applicable", "evidence": "none", "not_applicable_reason": "skip",
    }
    with pytest.raises(PydanticValidationError):
        Review(id="r1", title="Review", created_by="me", limitations=[],
               target_id="a1", target_version=1, target_content_hash="0" * 64,
               reviewer="me", purpose_and_scope="scope", target_standard_and_version="std",
               dimensions=dimensions, overall="pass")


def test_failed_veto_dimension_forces_overall_fail():
    dimensions = {
        name: {"status": "pass", "evidence": "checked"}
        for name in ReviewDimension
    }
    dimensions[ReviewDimension.research_integrity] = {"status": "fail", "evidence": "fabricated"}
    with pytest.raises(PydanticValidationError):
        Review(id="r1", title="Review", created_by="me", limitations=[],
               target_id="a1", target_version=1, target_content_hash="0" * 64,
               reviewer="me", purpose_and_scope="scope", target_standard_and_version="std",
               dimensions=dimensions, overall="pass")


def test_not_applicable_requires_a_reason():
    dimensions = {
        name: {"status": "pass", "evidence": "checked"}
        for name in ReviewDimension
    }
    dimensions[ReviewDimension.visual_communication] = {"status": "not_applicable", "evidence": "none"}
    with pytest.raises(PydanticValidationError):
        Review(id="r1", title="Review", created_by="me", limitations=[],
               target_id="a1", target_version=1, target_content_hash="0" * 64,
               reviewer="me", purpose_and_scope="scope", target_standard_and_version="std",
               dimensions=dimensions, overall=ReviewStatus.passed)
