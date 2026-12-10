"""Research domain model.

The domain layer knows nothing about SQLite, HTTP, MCP or any model vendor.
Unknown fields are rejected rather than silently dropped, because a dropped
field is a lost scientific fact.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SCHEMA_VERSION = 1

ID_PATTERN = r"^[A-Za-z][A-Za-z0-9_-]{0,59}$"
Identifier = Annotated[str, Field(pattern=ID_PATTERN)]
_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
             *(f"LPT{i}" for i in range(1, 10))}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class DataClassification(str, Enum):
    public = "public"
    internal = "internal"
    confidential = "confidential"
    restricted = "restricted"


class SourceKind(str, Enum):
    experiment = "experiment"
    public = "public"
    simulation = "simulation"
    diagram = "diagram"
    literature = "literature"
    original = "original"
    ai_concept = "ai_concept"


class ObjectStatus(str, Enum):
    draft = "draft"
    planned = "planned"
    active = "active"
    completed = "completed"
    failed = "failed"
    abandoned = "abandoned"
    archived = "archived"
    blocked = "blocked"
    deprecated = "deprecated"


class RunStatus(str, Enum):
    pending = "pending"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
    cancelled = "cancelled"
    blocked = "blocked"


class ArtifactState(str, Enum):
    draft = "draft"
    generated = "generated"
    machine_checked = "machine_checked"
    human_reviewed = "human_reviewed"
    approved = "approved"
    released = "released"
    needs_revision = "needs_revision"
    rejected = "rejected"
    blocked = "blocked"
    stale = "stale"
    superseded = "superseded"


class EvidenceKind(str, Enum):
    """How a piece of literature evidence relates to the source text."""

    quote = "quote"
    transcription = "transcription"
    paraphrase = "paraphrase"
    ai_inference = "ai_inference"


class ReadStatus(str, Enum):
    unread = "unread"
    read = "read"
    verified = "verified"


class ClaimStatus(str, Enum):
    proposed = "proposed"
    supported = "supported"
    contested = "contested"
    refuted = "refuted"
    accepted = "accepted"
    withdrawn = "withdrawn"


class ReviewDimension(str, Enum):
    scientific_correctness = "scientific_correctness"
    academic_compliance = "academic_compliance"
    visual_communication = "visual_communication"
    editability = "editability"
    reproducibility = "reproducibility"
    research_integrity = "research_integrity"


class ReviewStatus(str, Enum):
    passed = "pass"
    needs_revision = "needs_revision"
    failed = "fail"
    not_applicable = "not_applicable"
    pending = "pending"


VETO_DIMENSIONS = (ReviewDimension.scientific_correctness, ReviewDimension.research_integrity)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class SourceRecord(StrictModel):
    """Where the content came from, and where exactly to check it."""

    kind: SourceKind
    reference: str = Field(min_length=1)
    locator: str | None = Field(default=None, description="Page, section, figure or table number.")
    doi: str | None = None
    url: str | None = None
    license: str | None = None
    retrieved_at: str | None = None
    unverified: list[str] = Field(default_factory=list)


class FileRef(StrictModel):
    """A workspace-relative file plus the digest observed when it was registered."""

    path: str = Field(min_length=1)
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    size_bytes: int = Field(ge=0)
    role: Literal["raw", "processed", "source", "output", "log", "evidence"]


class ResearchObject(StrictModel):
    """Metadata shared by every research object.

    ``id`` names the object across versions; ``version`` and ``content_hash``
    name one concrete state of it.
    """

    id: Identifier
    kind: str
    schema_version: int = SCHEMA_VERSION
    version: int = Field(default=1, ge=1)
    project_id: Identifier | None = None
    title: str = Field(min_length=1)
    description: str | None = None
    created_at: str = Field(default_factory=utc_now)
    updated_at: str = Field(default_factory=utc_now)
    created_by: str = Field(min_length=1)
    status: ObjectStatus = ObjectStatus.draft
    classification: DataClassification = DataClassification.internal
    source: SourceRecord | None = None
    references: list[str] = Field(default_factory=list)
    dependencies: list[Identifier] = Field(default_factory=list)
    content_hash: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    limitations: list[str]

    @field_validator("id")
    @classmethod
    def _reject_reserved_ids(cls, value: str) -> str:
        if value.upper() in _RESERVED:
            raise ValueError(f"Reserved identifier: {value!r}")
        return value

    def hashable_payload(self) -> dict[str, Any]:
        """Content that defines this version, excluding bookkeeping fields.

        Process state (``status``, ``state``) is deliberately excluded: moving an
        artifact through the release gate must not change what its content is,
        otherwise a recorded approval would invalidate itself.
        """
        payload = self.model_dump(mode="json")
        for volatile in ("content_hash", "created_at", "updated_at", "version", "status", "state"):
            payload.pop(volatile, None)
        return payload


class Project(ResearchObject):
    kind: Literal["project"] = "project"
    question: str | None = Field(default=None, description="Scientific question under study.")
    hypothesis: str | None = None


class Experiment(ResearchObject):
    kind: Literal["experiment"] = "experiment"
    purpose: str = Field(min_length=1)
    performed_on: str | None = None
    operator: str | None = None
    sample_ids: list[str] = Field(default_factory=list)
    instrument: str | None = None
    procedure: list[str] = Field(default_factory=list)
    parameters: dict[str, str] = Field(default_factory=dict)
    anomalies: list[str] = Field(default_factory=list)
    domain: dict[str, Any] = Field(
        default_factory=dict,
        description="Discipline-specific metadata validated by a domain extension schema.",
    )


class Dataset(ResearchObject):
    kind: Literal["dataset"] = "dataset"
    experiment_id: Identifier | None = None
    files: list[FileRef] = Field(default_factory=list)
    units: dict[str, str] = Field(default_factory=dict)
    raw_protected: bool = True


class Run(ResearchObject):
    kind: Literal["run"] = "run"
    dataset_ids: list[Identifier] = Field(default_factory=list)
    tool: str = Field(min_length=1)
    tool_version: str | None = None
    code_revision: str | None = None
    parameters: dict[str, Any] = Field(default_factory=dict)
    environment: dict[str, str] = Field(default_factory=dict)
    run_status: RunStatus = RunStatus.pending
    started_at: str | None = None
    finished_at: str | None = None
    reason: str | None = Field(default=None, description="Why this processing step was run.")
    log_path: str | None = None


class Artifact(ResearchObject):
    kind: Literal["artifact"] = "artifact"
    run_id: Identifier | None = None
    artifact_type: str = Field(min_length=1)
    files: list[FileRef] = Field(default_factory=list)
    state: ArtifactState = ArtifactState.draft
    standard_id: str | None = Field(default=None, description="Bound academic standard and version.")
    caption: str | None = None


class ResearchQuestion(ResearchObject):
    """A scientific question the project sets out to answer."""

    kind: Literal["research_question"] = "research_question"
    question: str = Field(min_length=1)
    motivation: str | None = None
    scope: str | None = Field(default=None, description="What the question does and does not cover.")
    answered: bool = False


class Hypothesis(ResearchObject):
    """A testable proposition, with what would count against it."""

    kind: Literal["hypothesis"] = "hypothesis"
    question_id: Identifier | None = None
    statement: str = Field(min_length=1)
    falsification: str = Field(
        min_length=1, description="What observation would count against this hypothesis.")
    predictions: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)


class Sample(ResearchObject):
    """A physical sample, so its identity survives across experiments."""

    kind: Literal["sample"] = "sample"
    sample_code: str = Field(min_length=1)
    composition: str | None = None
    preparation: str | None = None
    storage: str | None = None
    parent_sample_id: Identifier | None = None


class Instrument(ResearchObject):
    """An instrument and the configuration it was used in."""

    kind: Literal["instrument"] = "instrument"
    instrument_type: str = Field(min_length=1)
    manufacturer: str | None = None
    model: str | None = None
    serial: str | None = None
    configuration: dict[str, str] = Field(default_factory=dict)
    calibration: str | None = Field(default=None, description="Calibration basis and date.")
    calibration_due: str | None = None


class Model(ResearchObject):
    """A scientific computation model, with the range it is valid in."""

    kind: Literal["model"] = "model"
    model_type: str = Field(min_length=1)
    equations: str | None = None
    assumptions: list[str] = Field(default_factory=list)
    parameters: dict[str, str] = Field(default_factory=dict)
    validity_range: str | None = Field(
        default=None, description="Where the model is applicable and where it is not.")
    software: str | None = None
    reference_ids: list[Identifier] = Field(default_factory=list)


class AgentActivity(ResearchObject):
    """One AI operation, with its scope and whether a human approved it."""

    kind: Literal["agent_activity"] = "agent_activity"
    agent: str = Field(min_length=1)
    action: str = Field(min_length=1)
    target_id: Identifier | None = None
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    rationale: str | None = None
    requires_human_approval: bool = True
    approved_by: str | None = None
    approved_at: str | None = None

    @model_validator(mode="after")
    def _approval_is_recorded(self) -> "AgentActivity":
        if self.approved_by and not self.approved_at:
            raise ValueError("An approval needs the time it was given")
        if self.approved_at and not self.approved_by:
            raise ValueError("An approval needs the person who gave it")
        return self


class Reference(ResearchObject):
    """A literature or external source, with the exact position it was read at."""

    kind: Literal["reference"] = "reference"
    doi: str | None = None
    url: str | None = None
    stable_id: str | None = Field(default=None, description="Any other stable identifier.")
    locator: str | None = Field(
        default=None, description="Page, section, figure or table number the evidence comes from.")
    evidence_kind: EvidenceKind = EvidenceKind.paraphrase
    excerpt: str | None = None
    read_status: ReadStatus = ReadStatus.unread
    read_by: str | None = None
    read_at: str | None = None

    @model_validator(mode="after")
    def _identifier_and_reading(self) -> "Reference":
        if not (self.doi or self.url or self.stable_id):
            raise ValueError("A reference needs a DOI, a URL or another stable identifier")
        if self.read_status is ReadStatus.verified:
            if not (self.read_by and self.read_at and self.locator):
                raise ValueError(
                    "A verified reference needs read_by, read_at and the exact locator; "
                    "matching a title or abstract is not verification"
                )
        elif self.read_status is ReadStatus.read and not self.locator:
            raise ValueError("A read reference needs the locator it was read at")
        return self


class Claim(ResearchObject):
    """A scientific assertion with its supporting and contradicting evidence."""

    kind: Literal["claim"] = "claim"
    statement: str = Field(min_length=1)
    applicability: str | None = None
    model_assumptions: list[str] = Field(default_factory=list)
    uncertainty: str | None = None
    alternative_explanations: list[str] = Field(default_factory=list)
    claim_status: ClaimStatus = ClaimStatus.proposed


class DimensionReview(StrictModel):
    status: ReviewStatus
    evidence: str = Field(min_length=1)
    not_applicable_reason: str | None = None

    @model_validator(mode="after")
    def _require_reason(self) -> "DimensionReview":
        if self.status is ReviewStatus.not_applicable and not self.not_applicable_reason:
            raise ValueError("not_applicable requires a reason")
        return self


class Review(ResearchObject):
    kind: Literal["review"] = "review"
    target_id: Identifier
    target_version: int = Field(ge=1)
    target_content_hash: str = Field(pattern=r"^[0-9a-f]{64}$")
    reviewer: str = Field(min_length=1)
    reviewed_at: str = Field(default_factory=utc_now)
    purpose_and_scope: str = Field(min_length=1)
    target_standard_and_version: str = Field(min_length=1)
    dimensions: dict[ReviewDimension, DimensionReview]
    overall: ReviewStatus
    evidence_paths: list[str] = Field(default_factory=list)
    unresolved: list[str] = Field(default_factory=list)

    @field_validator("dimensions")
    @classmethod
    def _require_all_dimensions(
        cls, value: dict[ReviewDimension, DimensionReview]
    ) -> dict[ReviewDimension, DimensionReview]:
        missing = [item.value for item in ReviewDimension if item not in value]
        if missing:
            raise ValueError(f"Missing review dimensions: {', '.join(missing)}")
        for name in VETO_DIMENSIONS:
            if value[name].status == ReviewStatus.not_applicable:
                raise ValueError(f"{name.value} applies to every artifact and cannot be not_applicable")
        return value

    @field_validator("overall")
    @classmethod
    def _consistent_overall(cls, value: ReviewStatus, info: Any) -> ReviewStatus:
        dimensions: dict[ReviewDimension, DimensionReview] = info.data.get("dimensions") or {}
        if not dimensions:
            return value
        if any(dimensions[name].status == ReviewStatus.failed for name in VETO_DIMENSIONS):
            if value != ReviewStatus.failed:
                raise ValueError("A failed veto dimension forces overall=fail")
        if value == ReviewStatus.passed:
            blocking = {ReviewStatus.pending, ReviewStatus.needs_revision, ReviewStatus.failed}
            if any(item.status in blocking for item in dimensions.values()):
                raise ValueError("overall=pass conflicts with a pending, needs_revision or fail dimension")
        return value


OBJECT_MODELS: dict[str, type[ResearchObject]] = {
    "project": Project,
    "experiment": Experiment,
    "dataset": Dataset,
    "run": Run,
    "artifact": Artifact,
    "review": Review,
    "reference": Reference,
    "claim": Claim,
    "research_question": ResearchQuestion,
    "hypothesis": Hypothesis,
    "sample": Sample,
    "instrument": Instrument,
    "model": Model,
    "agent_activity": AgentActivity,
}


def model_for(kind: str) -> type[ResearchObject]:
    from .errors import ValidationError

    try:
        return OBJECT_MODELS[kind]
    except KeyError:
        raise ValidationError(f"Unknown object kind: {kind!r}") from None


def build(kind: str, payload: dict[str, Any]) -> ResearchObject:
    """Validate ``payload`` as ``kind`` and reject unknown fields."""
    from .errors import ValidationError
    from pydantic import ValidationError as PydanticValidationError

    try:
        return model_for(kind).model_validate(payload)
    except PydanticValidationError as exc:
        raise ValidationError(_format_errors(exc)) from None


def _format_errors(exc: Any) -> str:
    parts = []
    for error in exc.errors():
        location = ".".join(str(item) for item in error["loc"]) or "<root>"
        parts.append(f"{location}: {error['msg']}")
    return "; ".join(parts)


__all__ = [
    "SCHEMA_VERSION", "ID_PATTERN", "Identifier", "utc_now",
    "DataClassification", "SourceKind", "ObjectStatus", "RunStatus", "ArtifactState",
    "ReviewDimension", "ReviewStatus", "VETO_DIMENSIONS",
    "EvidenceKind", "ReadStatus", "ClaimStatus",
    "StrictModel", "SourceRecord", "FileRef", "ResearchObject",
    "Project", "Experiment", "Dataset", "Run", "Artifact", "DimensionReview", "Review",
    "Reference", "Claim", "ResearchQuestion", "Hypothesis", "Sample", "Instrument",
    "Model", "AgentActivity",
    "OBJECT_MODELS", "model_for", "build",
]
