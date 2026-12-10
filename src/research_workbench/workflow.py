"""Workflow definition, dependency validation and ordering.

A workflow is a DAG of nodes. Each node names a tool, the inputs it consumes,
the outputs it produces, its parameters and its dependencies. Nothing here
executes anything; this module only decides whether a definition is sound and
in which order it may run.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field, model_validator

from .errors import ValidationError
from .models import Identifier, StrictModel

WORKFLOW_SCHEMA_VERSION = 1


class NodeInput(StrictModel):
    """Where one named input comes from.

    Exactly one source must be given: another node's output, a registered
    dataset, or a workspace file.
    """

    name: str = Field(min_length=1)
    from_node: Identifier | None = None
    from_output: str | None = None
    dataset: Identifier | None = None
    path: str | None = None

    @model_validator(mode="after")
    def _exactly_one_source(self) -> "NodeInput":
        sources = [self.from_node is not None, self.dataset is not None, self.path is not None]
        if sum(sources) != 1:
            raise ValueError("An input needs exactly one of from_node, dataset or path")
        if self.from_node is not None and not self.from_output:
            raise ValueError("from_node requires from_output")
        if self.from_node is None and self.from_output is not None:
            raise ValueError("from_output requires from_node")
        return self


class WorkflowNode(StrictModel):
    id: Identifier
    tool: str = Field(min_length=1)
    title: str | None = None
    inputs: list[NodeInput] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    params: dict[str, Any] = Field(default_factory=dict)
    depends_on: list[Identifier] = Field(default_factory=list)
    timeout_seconds: int | None = Field(default=None, gt=0)
    max_attempts: int = Field(default=1, ge=1, le=5)
    cache: bool = True
    requires_review: bool = False
    environment: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _unique_names(self) -> "WorkflowNode":
        names = [item.name for item in self.inputs]
        if len(set(names)) != len(names):
            raise ValueError("Input names must be unique within a node")
        if len(set(self.outputs)) != len(self.outputs):
            raise ValueError("Output names must be unique within a node")
        if self.id in self.depends_on:
            raise ValueError("A node cannot depend on itself")
        return self


class WorkflowDefinition(StrictModel):
    schema_version: Literal[1]
    id: Identifier
    title: str = Field(min_length=1)
    description: str | None = None
    project_id: Identifier | None = None
    nodes: list[WorkflowNode] = Field(min_length=1)

    @model_validator(mode="after")
    def _unique_nodes(self) -> "WorkflowDefinition":
        ids = [node.id for node in self.nodes]
        if len(set(ids)) != len(ids):
            raise ValueError("Node IDs must be unique")
        return self

    def node(self, node_id: str) -> WorkflowNode:
        for item in self.nodes:
            if item.id == node_id:
                return item
        raise ValidationError(f"Unknown node: {node_id}")


def parse_definition(payload: dict[str, Any]) -> WorkflowDefinition:
    from pydantic import ValidationError as PydanticValidationError

    try:
        return WorkflowDefinition.model_validate(payload)
    except PydanticValidationError as exc:
        parts = []
        for error in exc.errors():
            location = ".".join(str(item) for item in error["loc"]) or "<root>"
            parts.append(f"{location}: {error['msg']}")
        raise ValidationError("; ".join(parts)) from None


def validate_dependencies(definition: WorkflowDefinition) -> None:
    """Reject references to unknown nodes and inputs that are not upstream."""
    known = {node.id for node in definition.nodes}
    for node in definition.nodes:
        for dependency in node.depends_on:
            if dependency not in known:
                raise ValidationError(f"Node {node.id} depends on unknown node {dependency}")
        ancestors = _ancestors(definition, node.id)
        for item in node.inputs:
            if item.from_node is None:
                continue
            if item.from_node not in known:
                raise ValidationError(f"Node {node.id} reads from unknown node {item.from_node}")
            if item.from_node not in ancestors:
                raise ValidationError(
                    f"Node {node.id} reads from {item.from_node}, which is not declared as a dependency"
                )
            producer = definition.node(item.from_node)
            if item.from_output not in producer.outputs:
                raise ValidationError(
                    f"Node {item.from_node} does not produce output {item.from_output!r}"
                )


def _ancestors(definition: WorkflowDefinition, node_id: str) -> set[str]:
    seen: set[str] = set()
    frontier = list(definition.node(node_id).depends_on)
    while frontier:
        current = frontier.pop()
        if current in seen:
            continue
        seen.add(current)
        frontier.extend(definition.node(current).depends_on)
    return seen


def find_cycle(definition: WorkflowDefinition) -> list[str] | None:
    """Return one cycle as a node-ID path, or ``None`` when the graph is acyclic."""
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(node_id: str) -> list[str] | None:
        state[node_id] = 1
        stack.append(node_id)
        for dependency in definition.node(node_id).depends_on:
            if state.get(dependency, 0) == 0:
                found = visit(dependency)
                if found:
                    return found
            elif state.get(dependency) == 1:
                return stack[stack.index(dependency):] + [dependency]
        stack.pop()
        state[node_id] = 2
        return None

    for node in definition.nodes:
        if state.get(node.id, 0) == 0:
            found = visit(node.id)
            if found:
                return found
    return None


def topological_order(definition: WorkflowDefinition) -> list[str]:
    """Dependencies first. Ties are broken by node ID so runs are reproducible."""
    cycle = find_cycle(definition)
    if cycle:
        raise ValidationError("Dependency cycle: " + " -> ".join(cycle))
    remaining = {node.id: set(node.depends_on) for node in definition.nodes}
    order: list[str] = []
    while remaining:
        ready = sorted(node_id for node_id, deps in remaining.items() if not deps)
        if not ready:
            raise ValidationError("Dependency cycle detected while ordering nodes")
        for node_id in ready:
            order.append(node_id)
            del remaining[node_id]
        for deps in remaining.values():
            deps.difference_update(ready)
    return order


def descendants(definition: WorkflowDefinition, node_id: str) -> set[str]:
    """Every node that transitively depends on ``node_id``."""
    result: set[str] = set()
    frontier = [node_id]
    while frontier:
        current = frontier.pop()
        for node in definition.nodes:
            if current in node.depends_on and node.id not in result:
                result.add(node.id)
                frontier.append(node.id)
    return result


def workflow_json_schema() -> dict[str, Any]:
    schema = WorkflowDefinition.model_json_schema(mode="serialization")
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["$id"] = (
        "https://github.com/linkeyFuns/AI-Research-Workbench/schemas/workflow.v"
        f"{WORKFLOW_SCHEMA_VERSION}.json"
    )
    schema["title"] = f"workflow.v{WORKFLOW_SCHEMA_VERSION}"
    return schema
