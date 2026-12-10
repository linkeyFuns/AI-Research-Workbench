"""Workflow execution: ordering, caching, failure propagation and review gates.

The adapter used here is a **test adapter**. It exists only to exercise the
engine and is not a claim that any external tool is integrated.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from research_workbench.workflow import parse_definition
from research_workbench.workflow_run import ToolRegistry, ToolRequest, ToolResult, WorkflowRunner


class RecordingAdapter:
    """Test adapter: writes one file per declared output and records its calls."""

    name = "test_adapter"

    def __init__(self, version: str = "1.0", fail_on: set[str] | None = None):
        self._version = version
        self.fail_on = fail_on or set()
        self.calls: list[str] = []

    def version(self) -> str:
        return self._version

    def run(self, request: ToolRequest) -> ToolResult:
        self.calls.append(request.node.id)
        if request.node.id in self.fail_on:
            raise RuntimeError("deliberate failure")
        request.output_dir.mkdir(parents=True, exist_ok=True)
        outputs = {}
        for name in request.node.outputs:
            path = request.output_dir / f"{name}.txt"
            content = "|".join(f"{key}={value.name}" for key, value in sorted(request.inputs.items()))
            path.write_text(f"{request.node.id}:{name}:{request.params}:{content}\n",
                            encoding="utf-8", newline="\n")
            outputs[name] = path
        return ToolResult(outputs=outputs, log=f"ran {request.node.id}")


@pytest.fixture
def run_object(registry):
    return registry.create("run", {
        "id": "run-test", "title": "Workflow run", "created_by": "tester",
        "tool": "research_workbench.workflow", "limitations": [],
    }, "tester")


def make_runner(workspace, registry, gate, adapter) -> WorkflowRunner:
    tools = ToolRegistry()
    tools.register(adapter)
    return WorkflowRunner(workspace, registry, gate, tools, code_revision="rev-1")


def node(node_id: str, **overrides) -> dict:
    payload = {"id": node_id, "tool": "test_adapter", "outputs": ["figure"]}
    payload.update(overrides)
    return payload


def definition(*nodes) -> dict:
    return {"schema_version": 1, "id": "wf-1", "title": "Test workflow", "nodes": list(nodes)}


def test_nodes_run_in_dependency_order(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    parsed = parse_definition(definition(
        node("b", depends_on=["a"], inputs=[{"name": "in", "from_node": "a", "from_output": "figure"}]),
        node("a"),
    ))
    report = make_runner(workspace, registry, gate, adapter).run(parsed, "tester", "run-test")
    assert adapter.calls == ["a", "b"]
    assert report["status"] == "succeeded"
    assert {item["status"] for item in report["nodes"]} == {"succeeded"}


def test_identical_inputs_and_params_reuse_the_cache(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    parsed = parse_definition(definition(node("a")))
    runner = make_runner(workspace, registry, gate, adapter)
    first = runner.run(parsed, "tester", "run-test")
    second = runner.run(parsed, "tester", "run-test")
    assert adapter.calls == ["a"]
    assert first["nodes"][0]["status"] == "succeeded"
    assert second["nodes"][0]["status"] == "cached"


def test_changed_parameters_invalidate_the_cache(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    runner = make_runner(workspace, registry, gate, adapter)
    runner.run(parse_definition(definition(node("a", params={"window": 10}))), "tester", "run-test")
    runner.run(parse_definition(definition(node("a", params={"window": 20}))), "tester", "run-test")
    assert adapter.calls == ["a", "a"]


def test_changed_tool_version_invalidates_the_cache(workspace, registry, gate, run_object):
    parsed = parse_definition(definition(node("a")))
    first = RecordingAdapter(version="1.0")
    make_runner(workspace, registry, gate, first).run(parsed, "tester", "run-test")
    second = RecordingAdapter(version="2.0")
    make_runner(workspace, registry, gate, second).run(parsed, "tester", "run-test")
    assert second.calls == ["a"]


def test_changed_input_content_invalidates_the_cache(workspace, registry, gate, run_object):
    source = workspace.directory("datasets_raw") / "raw.csv"
    source.write_text("a,b\n1,2\n", encoding="utf-8", newline="\n")
    parsed = parse_definition(definition(
        node("a", inputs=[{"name": "raw", "path": "datasets/raw/raw.csv"}])))
    adapter = RecordingAdapter()
    runner = make_runner(workspace, registry, gate, adapter)
    runner.run(parsed, "tester", "run-test")
    runner.run(parsed, "tester", "run-test")
    assert adapter.calls == ["a"]
    source.write_text("a,b\n1,3\n", encoding="utf-8", newline="\n")
    runner.run(parsed, "tester", "run-test")
    assert adapter.calls == ["a", "a"]


def test_cache_is_not_reused_when_the_output_disappears(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    runner = make_runner(workspace, registry, gate, adapter)
    report = runner.run(parse_definition(definition(node("a"))), "tester", "run-test")
    produced = workspace.root / report["nodes"][0]["outputs"]["figure"]
    produced.unlink()
    runner.run(parse_definition(definition(node("a"))), "tester", "run-test")
    assert adapter.calls == ["a", "a"]


def test_caching_can_be_disabled_per_node(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    runner = make_runner(workspace, registry, gate, adapter)
    parsed = parse_definition(definition(node("a", cache=False)))
    runner.run(parsed, "tester", "run-test")
    runner.run(parsed, "tester", "run-test")
    assert adapter.calls == ["a", "a"]


def test_failure_blocks_dependents_but_not_independent_nodes(workspace, registry, gate, run_object):
    adapter = RecordingAdapter(fail_on={"a"})
    parsed = parse_definition(definition(
        node("a"),
        node("b", depends_on=["a"], inputs=[{"name": "in", "from_node": "a", "from_output": "figure"}]),
        node("c"),
    ))
    report = make_runner(workspace, registry, gate, adapter).run(parsed, "tester", "run-test")
    statuses = {item["node"]: item["status"] for item in report["nodes"]}
    assert statuses == {"a": "failed", "b": "blocked", "c": "succeeded"}
    assert report["status"] == "failed"


def test_retries_are_attempted_before_giving_up(workspace, registry, gate, run_object):
    adapter = RecordingAdapter(fail_on={"a"})
    parsed = parse_definition(definition(node("a", max_attempts=3)))
    report = make_runner(workspace, registry, gate, adapter).run(parsed, "tester", "run-test")
    assert adapter.calls == ["a", "a", "a"]
    assert report["nodes"][0]["attempts"] == 3


def test_unknown_tool_fails_only_that_node(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    parsed = parse_definition(definition(node("a", tool="not_registered"), node("b")))
    report = make_runner(workspace, registry, gate, adapter).run(parsed, "tester", "run-test")
    statuses = {item["node"]: item["status"] for item in report["nodes"]}
    assert statuses == {"a": "failed", "b": "succeeded"}


def test_review_requirement_blocks_downstream_nodes(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    parsed = parse_definition(definition(
        node("a", requires_review=True),
        node("b", depends_on=["a"], inputs=[{"name": "in", "from_node": "a", "from_output": "figure"}]),
        node("c"),
    ))
    report = make_runner(workspace, registry, gate, adapter).run(parsed, "tester", "run-test")
    statuses = {item["node"]: item["status"] for item in report["nodes"]}
    assert statuses == {"a": "awaiting_review", "b": "blocked", "c": "succeeded"}
    assert report["status"] == "awaiting_review"
    artifact_id = report["nodes"][0]["artifact_id"]
    artifact = registry.get(artifact_id)
    assert artifact.state.value == "machine_checked"
    assert registry.registered_files(artifact_id)


def test_missing_input_file_fails_the_node(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    parsed = parse_definition(definition(
        node("a", inputs=[{"name": "raw", "path": "datasets/raw/absent.csv"}])))
    report = make_runner(workspace, registry, gate, adapter).run(parsed, "tester", "run-test")
    assert report["nodes"][0]["status"] == "failed"
    assert adapter.calls == []


def test_cancel_stops_the_run_before_the_next_node(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    runner = make_runner(workspace, registry, gate, adapter)
    runner.request_cancel("run-test")
    parsed = parse_definition(definition(node("a"), node("b"), node("c")))
    report = runner.run(parsed, "tester", "run-test")
    assert adapter.calls == []
    assert {item["status"] for item in report["nodes"]} == {"cancelled"}
    assert report["status"] == "cancelled"


def test_cancel_marker_lives_in_the_runs_directory(workspace, registry, gate, run_object):
    runner = make_runner(workspace, registry, gate, RecordingAdapter())
    path = runner.request_cancel("run-test")
    assert path == workspace.directory("runs") / "run-test.cancel"
    assert runner.is_cancelled("run-test")


def test_cancel_blocks_downstream_nodes(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    runner = make_runner(workspace, registry, gate, adapter)
    runner.request_cancel("run-test")
    parsed = parse_definition(definition(
        node("a"),
        node("b", depends_on=["a"], inputs=[{"name": "in", "from_node": "a", "from_output": "figure"}]),
    ))
    report = runner.run(parsed, "tester", "run-test")
    statuses = {item["node"]: item["status"] for item in report["nodes"]}
    assert statuses == {"a": "cancelled", "b": "cancelled"}


def test_resume_reuses_nodes_that_already_finished(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    runner = make_runner(workspace, registry, gate, adapter)
    parsed = parse_definition(definition(node("a"), node("b")))
    first = runner.run(parsed, "tester", "run-test")
    assert adapter.calls == ["a", "b"]
    adapter.calls.clear()
    second = runner.run(parsed, "tester", "run-test", resume=True)
    assert adapter.calls == []
    assert {item["status"] for item in second["nodes"]} == {"succeeded"}
    assert "resumed from the earlier attempt" in second["nodes"][0]["log"]


def test_resume_reruns_a_node_whose_output_disappeared(workspace, registry, gate, run_object):
    adapter = RecordingAdapter()
    runner = make_runner(workspace, registry, gate, adapter)
    parsed = parse_definition(definition(node("a")))
    report = runner.run(parsed, "tester", "run-test")
    (workspace.root / report["nodes"][0]["outputs"]["figure"]).unlink()
    adapter.calls.clear()
    runner.run(parsed, "tester", "run-test", resume=True)
    assert adapter.calls == ["a"]


def test_resume_reruns_a_failed_node(workspace, registry, gate, run_object):
    failing = RecordingAdapter(fail_on={"a"})
    runner = make_runner(workspace, registry, gate, failing)
    parsed = parse_definition(definition(node("a")))
    assert runner.run(parsed, "tester", "run-test")["status"] == "failed"
    working = RecordingAdapter()
    make_runner(workspace, registry, gate, working).run(parsed, "tester", "run-test", resume=True)
    assert working.calls == ["a"]


def test_a_fresh_run_does_not_resume(workspace, registry, gate, run_object):
    """Without --resume the earlier attempt is ignored; only the cache may apply."""
    adapter = RecordingAdapter()
    runner = make_runner(workspace, registry, gate, adapter)
    parsed = parse_definition(definition(node("a", cache=False)))
    runner.run(parsed, "tester", "run-test")
    adapter.calls.clear()
    runner.run(parsed, "tester", "run-test")
    assert adapter.calls == ["a"]
    resumed = runner.run(parsed, "tester", "run-test", resume=True)
    assert "resumed from the earlier attempt" in resumed["nodes"][0]["log"]
