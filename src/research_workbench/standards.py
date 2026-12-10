"""Academic standards registry.

The repository's ``00_Standards`` files were written at different times with
different shapes. This module reads them as they are, normalises what is
actually present, and records every absent or unverified field instead of
filling it in. A standard that has not been re-checked against its official
source is never presented as current.
"""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from typing import Any

import yaml
from pydantic import Field

from .errors import NotFound, ValidationError
from .models import StrictModel

STANDARDS_DIRECTORY = "00_Standards"

# Fields the registry needs before a standard can be bound to a formal task.
# ``version`` is deliberately not required: many official pages are living
# documents with no version number. Those bind by URL, exact source location
# and verification date instead, which ``anchor()`` decides.
REQUIRED_FIELDS = ("id", "name", "publisher", "scope", "verified_date",
                   "official_url", "source_location")

# What cannot be decided by a program and must stay a human check.
MANUAL_CHECKS = (
    "科学结论是否成立 / whether the scientific conclusion holds",
    "物理机制是否正确 / whether the physical mechanism is correct",
    "图像处理是否具有误导性 / whether image processing is misleading",
    "文献是否真正支持相关论断 / whether the literature actually supports the claim",
    "具体授权是否允许当前使用场景 / whether the licence covers this use",
)

STALE_AFTER_DAYS = 180

_PROFILE_KEYS = ("profile", "standard_profile", "standard")


class FigureConstraint(StrictModel):
    """Machine-checkable figure limits a standard actually states."""

    single_column_width_mm: float | None = None
    double_column_width_mm: float | None = None
    maximum_width_mm: float | None = None
    text_size_pt: tuple[float, float] | None = None
    preferred_vector_formats: list[str] = Field(default_factory=list)
    accepted_raster_formats: list[str] = Field(default_factory=list)
    vector_font_families: list[str] = Field(default_factory=list)
    raster_resolution_dpi: float | None = None
    requirement_level: str | None = None
    source_section: str | None = None


class StandardRule(StrictModel):
    """One stated rule, with the severity the source itself assigns.

    ``origin`` separates a statement taken from the official source from one the
    profile itself records as an application rule, so a local convention is
    never presented as an official requirement.
    """

    id: str | None = None
    statement: str = Field(min_length=1)
    severity: str | None = None
    origin: str = "source"


class StandardRecord(StrictModel):
    """One standard as recorded in the repository, with its gaps made explicit."""

    id: str
    source_file: str
    name: str | None = None
    publisher: str | None = None
    scope: str | None = None
    version: str | None = None
    effective_date: str | None = None
    verified_date: str | None = None
    official_url: str | None = None
    source_location: str | None = None
    verification_method: str | None = None
    url_checked_date: str | None = Field(
        default=None, description="When the URL was last confirmed reachable; this is not a content check.")
    version_note: str | None = None
    status: str | None = None
    limitations: list[str] = Field(default_factory=list)
    pending_verification: list[str] = Field(default_factory=list)
    usage_conditions: list[str] = Field(
        default_factory=list,
        description="Conditions for applying the standard; these do not block binding.")
    reference_type_codes: dict[str, str] = Field(
        default_factory=dict, description="Document type name to identifier code.")
    carrier_type_codes: dict[str, str] = Field(
        default_factory=dict, description="Electronic carrier name to identifier code.")
    rules: list[StandardRule] = Field(default_factory=list)
    figure: FigureConstraint | None = None
    missing: list[str] = Field(default_factory=list)

    @property
    def hard_stop_rules(self) -> list[str]:
        return [rule.statement for rule in self.rules if rule.severity == "hard_stop"]

    def anchor(self) -> str | None:
        """What makes this standard specific enough to bind to a formal task.

        A versioned standard binds by version. A living page with no version
        binds by official URL plus exact source location plus verification date.
        """
        # A version alone proves nothing if the record was never checked against
        # its official source.
        if not self.verified_date:
            return None
        if self.version:
            return f"version {self.version} verified {self.verified_date}"
        if self.official_url and self.source_location:
            return f"{self.official_url}#{self.source_location} verified {self.verified_date}"
        return None

    def binding_problems(self, today: date | None = None) -> list[str]:
        """Why this standard cannot yet be bound to a formal task."""
        problems = [f"missing field: {name}" for name in self.missing]
        if self.anchor() is None:
            problems.append("no version and no verifiable URL/location/date anchor")
        if self.pending_verification:
            problems.append(f"{len(self.pending_verification)} item(s) still pending verification")
        if self.verified_date is None:
            problems.append("never verified against the official source")
        else:
            age = _age_days(self.verified_date, today)
            if age is not None and age > STALE_AFTER_DAYS:
                problems.append(f"last verified {age} days ago; re-check the official source")
        return problems


def _age_days(value: str, today: date | None) -> int | None:
    try:
        parsed = datetime.strptime(str(value), "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None
    return ((today or date.today()) - parsed).days


def _first(profile: dict[str, Any], *names: str) -> Any:
    for name in names:
        value = profile.get(name)
        if value not in (None, "", []):
            return value
    return None


def _figure_constraint(profile: dict[str, Any]) -> FigureConstraint | None:
    guidance = profile.get("figure_guidance")
    if not isinstance(guidance, dict):
        guidance = {}
    dimensions = profile.get("dimensions")
    dimensions = dimensions if isinstance(dimensions, dict) else {}
    resolution = profile.get("raster_resolution_dpi")
    if isinstance(resolution, dict):
        resolution = _first(resolution, "minimum", "min", "value")
    text_size = guidance.get("text_size_pt")
    if isinstance(text_size, list) and len(text_size) == 2:
        text_size = (float(text_size[0]), float(text_size[1]))
    else:
        text_size = None

    constraint = FigureConstraint(
        single_column_width_mm=_as_float(_first(guidance, "typical_single_column_width_mm")
                                         or _first(dimensions, "single_column_mm", "single_column_width_mm")),
        double_column_width_mm=_as_float(_first(guidance, "typical_double_column_width_mm")
                                         or _first(dimensions, "double_column_mm", "double_column_width_mm")),
        maximum_width_mm=_as_float(_first(guidance, "maximum_width_mm")
                                    or _first(dimensions, "maximum_width_mm", "max_width_mm")),
        text_size_pt=text_size,
        preferred_vector_formats=list(guidance.get("preferred_vector_formats") or []),
        accepted_raster_formats=list(guidance.get("accepted_raster_formats") or []),
        vector_font_families=list(guidance.get("vector_font_families") or []),
        raster_resolution_dpi=_as_float(resolution),
        requirement_level=_first(guidance, "requirement_level"),
        source_section=_first(guidance, "source_section"),
    )
    if not any((constraint.single_column_width_mm, constraint.double_column_width_mm,
                constraint.maximum_width_mm,
                constraint.text_size_pt, constraint.preferred_vector_formats,
                constraint.vector_font_families, constraint.raster_resolution_dpi,
                constraint.accepted_raster_formats)):
        return None
    return constraint


def _as_text(value: Any) -> str | None:
    """Some profiles record a field as a list of statements; join them verbatim."""
    if value is None or value == "" or value == []:
        return None
    if isinstance(value, list):
        return "; ".join(str(item) for item in value)
    return str(value)


def _as_float(value: Any) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    return None


def _rules(profile: dict[str, Any]) -> list[StandardRule]:
    """Structured rules only; prose notes are not turned into rules."""
    parsed: list[StandardRule] = []
    rules = profile.get("rules")
    if isinstance(rules, list):
        for index, rule in enumerate(rules, start=1):
            if isinstance(rule, dict) and rule.get("statement"):
                parsed.append(StandardRule(
                    id=rule.get("id") or f"rule_{index}",
                    statement=str(rule["statement"]),
                    severity=rule.get("severity"),
                    origin=rule.get("origin", "source"),
                ))
    # Application rules the profile states itself are kept, but marked so they
    # are not mistaken for clauses of the official document.
    for index, statement in enumerate(profile.get("application_rules") or [], start=1):
        parsed.append(StandardRule(
            id=f"application_rule_{index}", statement=str(statement),
            severity="guidance", origin="profile",
        ))
    return parsed


def parse_standard(path: Path, root: Path) -> StandardRecord:
    document = yaml.safe_load(path.read_text(encoding="utf-8-sig")) or {}
    profile: dict[str, Any] = {}
    for key in _PROFILE_KEYS:
        if isinstance(document.get(key), dict):
            profile = document[key]
            break
    identifier = _first(profile, "id")
    if not identifier:
        raise ValidationError(f"{path.name} has no profile id")

    record = StandardRecord(
        id=str(identifier),
        source_file=path.resolve().relative_to(root.resolve()).as_posix(),
        name=_as_text(_first(profile, "name", "title", "english_title", "journal",
                             "standard_number", "target_journal")),
        publisher=_as_text(_first(profile, "publisher", "issuing_body", "institution",
                                  "publishing_host")),
        scope=_as_text(_first(profile, "scope", "applicability")),
        version=_as_text(_first(profile, "source_version", "profile_version",
                                "current_template_version")),
        effective_date=_as_text(_first(profile, "effective_date", "published_date",
                                       "announcement_date")),
        verified_date=_as_text(_first(profile, "verified_date")),
        official_url=_as_text(_first(profile, "source_url", "official_url")),
        source_location=_as_text(_first(profile, "source_location", "source_section")),
        verification_method=_as_text(_first(profile, "verification_method")),
        url_checked_date=_as_text(_first(profile, "url_checked_date")),
        version_note=_as_text(_first(profile, "version_note")),
        status=_as_text(_first(profile, "status", "profile_status")),
        limitations=[str(item) for item in (profile.get("limitations") or [])],
        pending_verification=[str(item) for item in (profile.get("pending_verification")
                                                     or profile.get("pending") or [])],
        usage_conditions=[str(item) for item in (profile.get("usage_conditions") or [])],
        reference_type_codes={str(k): str(v) for k, v in
                               (profile.get("reference_type_codes") or {}).items()},
        carrier_type_codes={str(k): str(v) for k, v in
                             (profile.get("carrier_type_codes") or {}).items()},
        rules=_rules(profile),
        figure=_figure_constraint(profile),
    )
    record.missing = [name for name in REQUIRED_FIELDS if getattr(record, name) in (None, "")]
    return record


def load_registry(root: Path, today: date | None = None) -> list[StandardRecord]:
    directory = root / STANDARDS_DIRECTORY
    if not directory.is_dir():
        raise NotFound(f"No standards directory at {directory}")
    records = []
    for path in sorted(directory.rglob("*.yaml")):
        records.append(parse_standard(path, root))
    if not records:
        raise NotFound(f"No standard profiles under {directory}")
    return records


def find(records: list[StandardRecord], standard_id: str) -> StandardRecord:
    for record in records:
        if record.id == standard_id:
            return record
    known = ", ".join(sorted(item.id for item in records))
    raise NotFound(f"Unknown standard {standard_id!r}; registered: {known}")


def _severity_counts(records: list[StandardRecord]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for record in records:
        for rule in record.rules:
            key = rule.severity or "unspecified"
            counts[key] = counts.get(key, 0) + 1
    return counts


def registry_report(records: list[StandardRecord], today: date | None = None) -> dict[str, Any]:
    return {
        "standards": len(records),
        "bindable": sum(1 for item in records if not item.binding_problems(today)),
        "with_figure_constraints": sum(1 for item in records if item.figure is not None),
        "with_pending_items": sum(1 for item in records if item.pending_verification),
        "with_structured_rules": sum(1 for item in records if item.rules),
        "without_structured_rules": sum(1 for item in records if not item.rules),
        "rule_severity_counts": _severity_counts(records),
        "rules_note": (
            "Only a minority of profiles record mandatory/recommended/exception rules in a "
            "structured form; the rest keep them as prose notes or limitations and are not "
            "converted into rules."
        ),
        "manual_checks": list(MANUAL_CHECKS),
        "records": [
            {
                "id": item.id,
                "source_file": item.source_file,
                "status": item.status,
                "verified_date": item.verified_date,
                "missing": item.missing,
                "pending_verification": item.pending_verification,
                "binding_problems": item.binding_problems(today),
            }
            for item in records
        ],
    }
