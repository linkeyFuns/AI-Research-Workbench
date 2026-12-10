"""Workflow definition: dependency validation, cycles and ordering."""

from __future__ import annotations

import pytest

from research_workbench.errors import ValidationError
from research_workbench.workflow import (WorkflowDefinition, descendants, find_cycle,
                                         parse_definition, topological_order,
                                         validate_dependencies, workflow_json_schema)


def node(node_id: str, **overrides) -> dict:
    payload = {"id": node_id, "tool": "workbench_generate", "outputs": ["figure"]}
    payload.update(overrides)
    return payload


def definition(*nodes, workflow_id: str = "wf-1") -> dict:
    return {"schema_version": 1, "id": workflow_id, "title": "Test workflow", "nodes": list(nodes)}


def test_linear_chain_orders_dependencies_first():
    parsed = parse_definition(definition(
        node("c", depends_on=["b"], inputs=[{"name": "in", "from_node": "b", "from_output": "figure"}]),
        node("b", depends_on=["a"], inputs=[{"name": "in", "from_node": "a", "from_output": "figure"}]),
        node("a"),
    ))
    validate_dependencies(parsed)
    assert topological_order(parsed) == ["a", "b", "c"]


def test_cycle_is_reported_with_the_path():
    parsed = parse_definition(definition(
        node("a", depends_on=["b"]),
        node("b", depends_on=["a"]),
    ))
    cycle = find_cycle(parsed)
    assert cycle is not None and cycle[0] == cycle[-1]
    with pytest.raises(ValidationError) as error:
        topological_order(parsed)
    assert "cycle" in str(error.value).lower()


def test_self_dependency_is_rejected():
    with pytest.raises(ValidationError):
        parse_definition(definition(node("a", depends_on=["a"])))


def test_unknown_dependency_is_rejected():
    parsed = parse_definition(definition(node("a", depends_on=["ghost"])))
    with pytest.raises(ValidationError):
        validate_dependencies(parsed)


def test_reading_an_undeclared_upstream_is_rejected():
    parsed = parse_definition(definition(
        node("a"),
        node("b", inputs=[{"name": "in", "from_node": "a", "from_output": "figure"}]),
    ))
    with pytest.raises(ValidationError) as error:
        validate_dependencies(parsed)
    assert "not declared as a dependency" in str(error.value)


def test_reading_an_undeclared_output_is_rejected():
    parsed = parse_definition(definition(
        node("a", outputs=["table"]),
        node("b", depends_on=["a"], inputs=[{"name": "in", "from_node": "a", "from_output": "figure"}]),
    ))
    with pytest.raises(ValidationError):
        validate_dependencies(parsed)


def test_input_needs_exactly_one_source():
    with pytest.raises(ValidationError):
        parse_definition(definition(node("a", inputs=[{"name": "in", "path": "x.csv",
                                                       "dataset": "ds-1"}])))
    with pytest.raises(ValidationError):
        parse_definition(definition(node("a", inputs=[{"name": "in"}])))
    with pytest.raises(ValidationError):
        parse_definition(definition(node("a", inputs=[{"name": "in", "from_node": "b"}])))


def test_unknown_fields_are_rejected():
    with pytest.raises(ValidationError):
        parse_definition(definition(node("a", smoothing="moving average")))


def test_duplicate_node_ids_are_rejected():
    with pytest.raises(ValidationError):
        parse_definition(definition(node("a"), node("a")))


def test_ordering_is_deterministic_for_independent_nodes():
    parsed = parse_definition(definition(node("z"), node("a"), node("m")))
    assert topological_order(parsed) == ["a", "m", "z"]


def test_descendants_follow_transitive_dependencies():
    parsed = parse_definition(definition(
        node("a"),
        node("b", depends_on=["a"]),
        node("c", depends_on=["b"]),
        node("d"),
    ))
    assert descendants(parsed, "a") == {"b", "c"}


def test_schema_is_versioned():
    schema = workflow_json_schema()
    assert schema["title"] == "workflow.v1"
    assert schema["$id"].endswith("workflow.v1.json")
