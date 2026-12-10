"""The MCP surface must stay scoped and fully described."""

from __future__ import annotations

import asyncio
import inspect
import json

import pytest

from research_workbench.mcp import WITHHELD, Context, build_server
from research_workbench.operations import open_session

pytest.importorskip("mcp", reason="the MCP server needs the mcp extra")


@pytest.fixture
def server(workspace):
    context = Context(workspace)
    try:
        yield build_server(context), context
    finally:
        context.close()


def tools_of(server):
    result = server.list_tools()
    if inspect.isawaitable(result):
        result = asyncio.run(result)
    return {tool.name: tool for tool in result}


def call(server, name, arguments):
    result = server.call_tool(name, arguments)
    if inspect.isawaitable(result):
        result = asyncio.run(result)
    return result


def test_expected_tools_are_exposed(server):
    names = set(tools_of(server[0]))
    assert {"workspace_describe", "object_list", "object_show", "trace_object",
            "dataset_verify", "artifact_inspect", "review_check", "standards_list",
            "standards_show", "doctor", "knowledge_card", "knowledge_experiment_report",
            "knowledge_weekly", "invalidate"} <= names


def test_no_approval_or_execution_tool_is_reachable(server):
    """An agent may inspect, but must not approve, release or run anything."""
    names = set(tools_of(server[0]))
    for withheld in WITHHELD:
        assert withheld not in names, withheld
    assert not any("approve" in name or "release" in name for name in names)
    assert not any("generate" in name or "run" in name for name in names)


def test_every_tool_states_permissions_effects_risk_and_errors(server):
    for name, tool in tools_of(server[0]).items():
        meta = tool.meta or {}
        assert meta.get("permissions"), name
        assert meta.get("side_effects"), name
        assert meta.get("risk_level") in {"low", "medium", "high"}, name
        assert isinstance(meta.get("error_types"), list), name
        assert tool.description, name


def test_read_only_tools_say_they_have_no_side_effects(server):
    for name, tool in tools_of(server[0]).items():
        if name in {"knowledge_card", "knowledge_experiment_report", "knowledge_weekly",
                    "invalidate"}:
            continue
        assert (tool.meta or {})["side_effects"] == "none", name
        assert (tool.meta or {})["risk_level"] == "low", name


def test_state_changing_tools_are_marked(server):
    tools = tools_of(server[0])
    assert tools["invalidate"].meta["risk_level"] == "medium"
    assert tools["invalidate"].meta["side_effects"] != "none"
    assert tools["knowledge_card"].meta["side_effects"] != "none"


def test_workspace_describe_reports_the_open_workspace(server):
    result = call(server[0], "workspace_describe", {})
    payload = json.loads(_text(result))
    assert payload["workspace_id"] == "test-workspace"
    assert payload["external_transfer"] == "deny"


def test_object_list_and_show_read_the_index(server):
    context = server[1]
    with open_session(context.workspace_path, context.standards_root) as session:
        session.registry.create("project", {"id": "p1", "title": "P", "created_by": "t",
                                    "limitations": []}, "t")
    listed = json.loads(_text(call(server[0], "object_list", {"kind": "project"})))
    assert listed[0]["id"] == "p1"
    shown = json.loads(_text(call(server[0], "object_show", {"object_id": "p1"})))
    assert shown["title"] == "P"
    assert shown["versions"]


def test_review_check_reports_what_is_missing_without_deciding(server):
    context = server[1]
    with open_session(context.workspace_path, context.standards_root) as session:
        session.registry.create("artifact", {"id": "art-1", "title": "A",
                                     "artifact_type": "figure", "created_by": "t",
                                     "limitations": []}, "t")
    payload = json.loads(_text(call(server[0], "review_check", {"artifact_id": "art-1"})))
    assert "current human approval" in payload["missing_for_release"]
    assert payload["state"] == "draft"


def test_knowledge_card_writes_a_note(server):
    context = server[1]
    with open_session(context.workspace_path, context.standards_root) as session:
        session.registry.create("reference", {"id": "ref-1", "title": "Paper",
                                      "created_by": "t", "doi": "10.1/x",
                                      "limitations": []}, "t")
    payload = json.loads(_text(call(server[0], "knowledge_card", {"reference_id": "ref-1"})))
    path = context.workspace.root / "knowledge" / "card-ref-1.md"
    assert path.is_file()
    assert payload["object"] == "ref-1"


def test_read_only_tools_do_not_change_the_index(server):
    context = server[1]
    with open_session(context.workspace_path, context.standards_root) as session:
        session.registry.create("project", {"id": "p1", "title": "P", "created_by": "t",
                                    "limitations": []}, "t")
        before = session.registry.events()
    call(server[0], "object_list", {"kind": "project"})
    call(server[0], "object_show", {"object_id": "p1"})
    call(server[0], "trace_object", {"object_id": "p1"})
    with open_session(context.workspace_path, context.standards_root) as session:
        assert session.registry.events() == before


def _text(result):
    """Extract the text payload from whatever the SDK returns."""
    if isinstance(result, str):
        return result
    content = getattr(result, "content", None)
    if content:
        first = content[0]
        return getattr(first, "text", str(first))
    for attribute in ("structuredContent", "structured_content", "data"):
        value = getattr(result, attribute, None)
        if value is not None:
            return json.dumps(value, ensure_ascii=False)
    return str(result)
