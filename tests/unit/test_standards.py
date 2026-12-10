"""Standards registry: gaps are recorded, never filled in."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
import yaml

from research_workbench.errors import NotFound, ValidationError
from research_workbench.gate import Gate
from research_workbench.standards import (REQUIRED_FIELDS, StandardRecord, find,
                                          load_registry, parse_standard, registry_report)

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_repository_standards_load():
    records = load_registry(REPO_ROOT)
    assert records
    assert all(record.id for record in records)


def test_every_record_states_its_missing_fields():
    for record in load_registry(REPO_ROOT):
        for name in record.missing:
            assert name in REQUIRED_FIELDS
            assert getattr(record, name) in (None, "")


def test_missing_fields_are_not_invented(tmp_path):
    path = tmp_path / "minimal.yaml"
    path.write_text(yaml.safe_dump({"profile": {"id": "x"}}), encoding="utf-8")
    record = parse_standard(path, tmp_path)
    assert record.id == "x"
    assert set(record.missing) >= {"name", "publisher", "scope", "verified_date",
                                   "official_url", "source_location"}
    assert record.name is None and record.version is None


def test_machine_checkable_figure_limits_are_extracted():
    record = find(load_registry(REPO_ROOT), "psst_author_guidelines")
    assert record.figure is not None
    assert record.figure.single_column_width_mm == 85.0
    assert record.figure.double_column_width_mm == 150.0
    assert record.figure.text_size_pt == (8.0, 12.0)
    assert "EPS" in record.figure.preferred_vector_formats


def test_hard_stop_rules_are_kept():
    record = find(load_registry(REPO_ROOT), "nature_materials_reference")
    assert record.hard_stop_rules
    assert any("other journals" in rule for rule in record.hard_stop_rules)


def test_prose_notes_are_not_turned_into_rules(tmp_path):
    """A profile that records only prose caveats must gain no rules."""
    path = tmp_path / "prose.yaml"
    path.write_text(yaml.safe_dump({
        "profile": {"id": "prose_only", "name": "Prose", "publisher": "P", "scope": "s",
                    "verified_date": "2026-12-10", "source_url": "https://example.org",
                    "source_location": "Section 1",
                    "notes": ["a caveat"], "limitations": ["another caveat"]},
    }), encoding="utf-8")
    record = parse_standard(path, tmp_path)
    assert record.rules == []
    assert record.limitations == ["another caveat"]


def test_every_repository_standard_is_bindable():
    """All 15 profiles now carry a verifiable anchor and no record gaps."""
    records = load_registry(REPO_ROOT)
    assert len(records) == 15
    for record in records:
        assert record.binding_problems() == [], record.id
        assert record.anchor(), record.id
        assert record.rules, record.id


def test_rule_origin_separates_official_clauses_from_profile_conventions():
    """A rule the profile states itself must not read as an official clause."""
    records = load_registry(REPO_ROOT)
    gum = find(records, "bipm_jcgm_gumsuite_2026")
    assert gum.rules
    assert {rule.origin for rule in gum.rules} == {"profile"}
    assert all(rule.severity == "guidance" for rule in gum.rules)

    acs = find(records, "acs_publications_ai_policy")
    assert {rule.origin for rule in acs.rules} == {"source"}


def test_pending_items_block_binding():
    record = StandardRecord(
        id="gapped", source_file="memory", name="Gapped", publisher="P", scope="s",
        verified_date="2026-12-10", official_url="https://example.org",
        source_location="Section 1", pending_verification=["clause 4 not read"],
    )
    assert any("pending verification" in problem for problem in record.binding_problems())


def test_usage_conditions_do_not_block_binding():
    """A condition for applying the standard is not a gap in the record."""
    records = load_registry(REPO_ROOT)
    for standard_id in ("bipm_jcgm_gumsuite_2026", "nature_materials_reference"):
        record = find(records, standard_id)
        assert record.usage_conditions
        assert record.pending_verification == []
        assert record.binding_problems() == []


def test_stale_verification_is_reported():
    record = find(load_registry(REPO_ROOT), "psst_author_guidelines")
    problems = record.binding_problems(today=date(2030, 1, 1))
    assert any("re-check the official source" in problem for problem in problems)


def test_unknown_standard_is_rejected():
    with pytest.raises(NotFound):
        find(load_registry(REPO_ROOT), "does-not-exist")


def test_file_without_an_id_is_rejected(tmp_path):
    path = tmp_path / "broken.yaml"
    path.write_text(yaml.safe_dump({"profile": {"scope": "x"}}), encoding="utf-8")
    with pytest.raises(ValidationError):
        parse_standard(path, tmp_path)


def test_registry_report_counts_gaps():
    report = registry_report(load_registry(REPO_ROOT))
    assert report["standards"] == len(report["records"])
    assert report["with_figure_constraints"] >= 1
    assert report["manual_checks"]


def test_release_requires_a_registered_standard_with_a_version(registry, gate):
    artifact = registry.create("artifact", {
        "id": "art-std", "title": "Figure", "artifact_type": "figure",
        "created_by": "tester", "standard_id": "not_registered", "limitations": [],
    }, "tester")
    gate.record_generation(artifact.id, "tester")
    gate.record_machine_check(artifact.id, {"x": 1}, "passed", "tester")
    review = {
        "id": "rev-std", "title": "Review", "created_by": "reviewer", "limitations": [],
        "target_id": artifact.id, "target_version": artifact.version,
        "target_content_hash": registry.get(artifact.id).content_hash,
        "reviewer": "reviewer", "purpose_and_scope": "scope",
        "target_standard_and_version": "unknown",
        "dimensions": {name: {"status": "pass", "evidence": "checked"} for name in (
            "scientific_correctness", "academic_compliance", "visual_communication",
            "editability", "reproducibility", "research_integrity")},
        "overall": "pass",
    }
    gate.record_human_review(review, "reviewer")
    gate.approve(artifact.id, reviewer="r", scope="s", standard="unknown", evidence="e",
                 unresolved=[], decision="approved", actor="r")

    strict = Gate(registry, standards=load_registry(REPO_ROOT))
    from research_workbench.errors import GateError

    with pytest.raises(GateError) as error:
        strict.release(artifact.id, "r")
    assert "Unknown standard" in str(error.value)


def test_release_rejects_a_standard_without_any_anchor(registry, gate):
    from research_workbench.errors import GateError

    unanchored = [StandardRecord(id="unanchored", source_file="memory", name="Unanchored",
                                 publisher="P", scope="s")]
    artifact = registry.create("artifact", {
        "id": "art-std2", "title": "Figure", "artifact_type": "figure",
        "created_by": "tester", "standard_id": "unanchored", "limitations": [],
    }, "tester")
    gate.record_generation(artifact.id, "tester")
    gate.record_machine_check(artifact.id, {"x": 1}, "passed", "tester")
    review = {
        "id": "rev-std2", "title": "Review", "created_by": "reviewer", "limitations": [],
        "target_id": artifact.id, "target_version": artifact.version,
        "target_content_hash": registry.get(artifact.id).content_hash,
        "reviewer": "reviewer", "purpose_and_scope": "scope",
        "target_standard_and_version": "RSC",
        "dimensions": {name: {"status": "pass", "evidence": "checked"} for name in (
            "scientific_correctness", "academic_compliance", "visual_communication",
            "editability", "reproducibility", "research_integrity")},
        "overall": "pass",
    }
    gate.record_human_review(review, "reviewer")
    gate.approve(artifact.id, reviewer="r", scope="s", standard="RSC", evidence="e",
                 unresolved=[], decision="approved", actor="r")

    strict = Gate(registry, standards=unanchored)
    with pytest.raises(GateError) as error:
        strict.release(artifact.id, "r")
    assert "anchor" in str(error.value)


def test_unversioned_page_binds_by_url_location_and_date(registry, gate):
    """A living page with no version still binds when the anchor is verifiable."""
    artifact = registry.create("artifact", {
        "id": "art-std3", "title": "Figure", "artifact_type": "figure",
        "created_by": "tester", "standard_id": "psst_author_guidelines", "limitations": [],
    }, "tester")
    gate.record_generation(artifact.id, "tester")
    gate.record_machine_check(artifact.id, {"x": 1}, "passed", "tester")
    review = {
        "id": "rev-std3", "title": "Review", "created_by": "reviewer", "limitations": [],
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

    record = find(load_registry(REPO_ROOT), "psst_author_guidelines")
    assert record.version is None
    assert record.anchor() is not None
    strict = Gate(registry, standards=load_registry(REPO_ROOT))
    assert strict.release(artifact.id, "r").state.value == "released"
