"""Versioned contract for the generation task file read by ``04_Toolkit``.

The toolkit reads a task JSON field by field. Anything the renderer does not
look at would be dropped without a word, which is a lost scientific fact. This
module mirrors the toolkit's actual contract so unknown fields are rejected
before a run, and so the contract can be published as JSON Schema.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal, Union

from pydantic import AliasChoices, ConfigDict, Field, model_validator

from .errors import ValidationError
from .models import Identifier, StrictModel, SourceKind

TASK_SCHEMA_VERSION = 1

THEME_NAMES = ("auto", "submission", "modern", "classic")
SLIDE_LAYOUTS = ("auto", "content", "section", "result", "figure_text", "comparison",
                 "process", "summary", "agenda", "three_column", "timeline", "metric", "takeaway")
POSTER_LAYOUTS = ("auto", "three_column", "graphical_abstract", "story", "classic", "classic_three_column")
DIAGRAM_KINDS = ("flow", "roadmap", "mechanism", "device")
PLOT_KINDS = ("line", "multipanel", "scatter", "histogram", "heatmap", "bar", "boxplot", "violin")

Millimetre = Annotated[float, Field(ge=25, le=1600)]
PosterMillimetre = Annotated[float, Field(ge=100, le=1600)]


class TaskInput(StrictModel):
    id: Identifier
    path: str = Field(min_length=1)
    source_kind: SourceKind | None = None
    source_reference: str | None = None


class TaskTarget(StrictModel):
    """The academic standard a task is bound to, plus what was actually checked."""

    name: str = Field(min_length=1)
    official_url: str | None = None
    checked_on: str | None = None
    requirements: str | None = None
    figure_width_mm: Millimetre | None = None
    poster_size_mm: list[PosterMillimetre] | None = None

    @model_validator(mode="after")
    def _size_pair(self) -> "TaskTarget":
        if self.poster_size_mm is not None and len(self.poster_size_mm) != 2:
            raise ValueError("poster_size_mm needs exactly two values")
        return self


class OutputBase(StrictModel):
    id: Identifier
    title: str | None = None
    caption: str | None = None
    purpose: str | None = None
    theme: str | None = None
    source_kind: SourceKind | None = None
    source_reference: str | None = None
    font_family: str | None = Field(
        default=None, description="Font family for figure labels; overrides the toolkit default.")

    @model_validator(mode="after")
    def _known_theme(self) -> "OutputBase":
        if self.theme is not None and self.theme not in THEME_NAMES:
            raise ValueError(f"Unknown theme: {self.theme}")
        return self


class AxisOutput(OutputBase):
    input: Identifier
    width_mm: Millimetre | None = None
    text_size_pt: float | None = Field(default=None, gt=0)
    source_note: str | None = None


class LineOutput(AxisOutput):
    type: Literal["line", "multipanel"]
    x_label: str | None = None
    x_unit: str | None = None
    y_label: str | None = None
    y_unit: str | None = None
    panel_height_mm: Millimetre | None = None
    titles: list[str] | None = None


class ScatterOutput(AxisOutput):
    type: Literal["scatter"]
    x_label: str | None = None
    x_unit: str | None = None
    y_label: str | None = None
    y_unit: str | None = None
    height_mm: Millimetre | None = None
    uncertainty_meaning: str | None = None
    uncertainty_reference: str | None = None


class ValueOutput(AxisOutput):
    type: Literal["histogram", "boxplot", "violin"]
    value_label: str | None = None
    value_unit: str | None = None
    height_mm: Millimetre | None = None
    bin_edges: list[float] | None = None


class HeatmapOutput(AxisOutput):
    type: Literal["heatmap"]
    x_label: str | None = None
    x_unit: str | None = None
    y_label: str | None = None
    y_unit: str | None = None
    color_label: str | None = None
    color_unit: str | None = None
    height_mm: Millimetre | None = None
    color_min: float | None = None
    color_max: float | None = None
    cmap: str | None = None
    aspect: str | float | None = None


class BarOutput(AxisOutput):
    type: Literal["bar"]
    category_label: str | None = None
    category_unit: str | None = None
    value_label: str | None = None
    value_unit: str | None = None
    height_mm: Millimetre | None = None
    bar_mode: str | None = None


class DiagramNode(StrictModel):
    id: Identifier
    label: str = Field(min_length=1)
    column: int | None = None
    row: int | None = None


class DiagramEdge(StrictModel):
    from_: Identifier = Field(validation_alias=AliasChoices("from", "from_"), serialization_alias="from")
    to: Identifier
    label: str | None = None
    directed: bool | None = None

    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class DiagramOutput(OutputBase):
    type: Literal["flow", "roadmap", "mechanism", "device"]
    title: str
    nodes: list[DiagramNode] = Field(min_length=1)
    edges: list[DiagramEdge] = Field(default_factory=list)
    width_mm: Millimetre | None = None

    @model_validator(mode="after")
    def _distinct_nodes(self) -> "DiagramOutput":
        ids = [node.id for node in self.nodes]
        if len(set(ids)) != len(ids):
            raise ValueError("Diagram nodes must have distinct IDs")
        known = set(ids)
        for edge in self.edges:
            if edge.from_ not in known or edge.to not in known:
                raise ValueError("Each diagram edge needs two existing node IDs")
            if edge.from_ == edge.to:
                raise ValueError("A diagram edge cannot start and end at the same node")
        return self


class CompositeOutput(OutputBase):
    type: Literal["composite"]
    figures: list[Identifier] = Field(min_length=1)
    columns: int | None = Field(default=None, ge=1)
    width_mm: Millimetre | None = None


class AssetOutput(OutputBase):
    type: Literal["asset"]
    input: Identifier


class PosterSection(StrictModel):
    heading: str = Field(min_length=1)
    paragraphs: list[str] = Field(default_factory=list)


class PosterOutput(OutputBase):
    type: Literal["poster"]
    title: str | None = None
    authors: str | None = None
    figures: list[Identifier] = Field(default_factory=list)
    sections: list[PosterSection] = Field(min_length=1)
    layout: str | None = None
    size_mm: list[PosterMillimetre] | None = None
    preview_dpi: int | None = Field(default=None, ge=36, le=300)

    @model_validator(mode="after")
    def _check_layout_and_size(self) -> "PosterOutput":
        if self.layout is not None and self.layout not in POSTER_LAYOUTS:
            raise ValueError(f"Unknown poster layout: {self.layout}")
        if self.size_mm is not None and len(self.size_mm) != 2:
            raise ValueError("size_mm needs exactly two values")
        return self


class TitledItem(StrictModel):
    title: str = Field(min_length=1)
    detail: str | None = None


class ColumnCard(StrictModel):
    heading: str | None = Field(default=None, validation_alias=AliasChoices("heading", "title"))
    body: str | None = Field(default=None, validation_alias=AliasChoices("body", "detail"))
    bullets: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class TimelineEvent(StrictModel):
    date: str | None = None
    title: str | None = None
    detail: str | None = None


class Metric(StrictModel):
    label: str = Field(min_length=1)
    value: str = Field(min_length=1)
    unit: str | None = None
    context: str | None = None


class ComparisonSide(StrictModel):
    heading: str = Field(min_length=1)
    bullets: list[str] = Field(default_factory=list)


class Slide(StrictModel):
    """One slide. ``art`` is injected by the workbench and must not be supplied."""

    title: str = Field(min_length=1)
    layout: str | None = None
    notes: str | None = None
    number: str | None = None
    subtitle: str | None = None
    key_result: str | None = None
    takeaway: str | None = None
    bullets: list[str] = Field(default_factory=list)
    items: list[Union[str, TitledItem]] = Field(default_factory=list)
    columns: list[ColumnCard] = Field(default_factory=list)
    cards: list[ColumnCard] = Field(default_factory=list)
    events: list[TimelineEvent] = Field(default_factory=list)
    metrics: list[Metric] = Field(default_factory=list)
    steps: list[Union[str, TitledItem]] = Field(default_factory=list)
    left: ComparisonSide | None = None
    right: ComparisonSide | None = None
    figures: list[Identifier] = Field(default_factory=list)
    table: list[list[str]] | None = None

    @model_validator(mode="after")
    def _check_layout_and_table(self) -> "Slide":
        if self.layout is not None and self.layout not in SLIDE_LAYOUTS:
            raise ValueError(f"Unknown slide layout: {self.layout}")
        if self.table is not None:
            if not self.table or not 1 <= len(self.table[0]) <= 6:
                raise ValueError("A table needs one to six columns")
            width = len(self.table[0])
            if any(len(row) != width for row in self.table):
                raise ValueError("A table must be rectangular")
        return self


class PresentationOutput(OutputBase):
    type: Literal["ppt"]
    title: str | None = None
    authors: str | None = None
    template: Identifier | None = None
    slides: list[Slide] = Field(min_length=1)


TaskOutput = Annotated[
    Union[LineOutput, ScatterOutput, ValueOutput, HeatmapOutput, BarOutput,
          DiagramOutput, CompositeOutput, AssetOutput, PosterOutput, PresentationOutput],
    Field(discriminator="type"),
]


class Task(StrictModel):
    schema_version: Literal[1]
    title: str = Field(min_length=1)
    authors: str | None = None
    purpose: str | None = None
    audience: str | None = None
    language: str = "zh-CN"
    theme: str | None = None
    target: TaskTarget | None = None
    inputs: list[TaskInput] = Field(default_factory=list)
    outputs: list[TaskOutput] = Field(min_length=1)

    @model_validator(mode="after")
    def _consistent_ids(self) -> "Task":
        if self.theme is not None and self.theme not in THEME_NAMES:
            raise ValueError(f"Unknown theme: {self.theme}")
        input_ids = [item.id for item in self.inputs]
        if len(set(input_ids)) != len(input_ids):
            raise ValueError("Input IDs must be unique")
        output_ids = [item.id for item in self.outputs]
        if len(set(output_ids)) != len(output_ids):
            raise ValueError("Output IDs must be unique")
        known = set(input_ids)
        for output in self.outputs:
            reference = getattr(output, "input", None)
            if reference is not None and reference not in known:
                raise ValueError(f"Output {output.id} refers to unknown input {reference}")
        return self


def validate_task(payload: dict[str, Any]) -> Task:
    """Validate a task file and reject anything the renderer would ignore."""
    from pydantic import ValidationError as PydanticValidationError

    try:
        return Task.model_validate(payload)
    except PydanticValidationError as exc:
        parts = []
        for error in exc.errors():
            location = ".".join(str(item) for item in error["loc"]) or "<root>"
            parts.append(f"{location}: {error['msg']}")
        raise ValidationError("; ".join(parts)) from None


def task_json_schema() -> dict[str, Any]:
    schema = Task.model_json_schema(mode="serialization")
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["$id"] = (
        "https://github.com/linkeyFuns/AI-Research-Workbench/schemas/task.v"
        f"{TASK_SCHEMA_VERSION}.json"
    )
    schema["title"] = f"task.v{TASK_SCHEMA_VERSION}"
    return schema
