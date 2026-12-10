"""The HTTP service exposes the same scoped operations and stays loopback-only."""

from __future__ import annotations

import json

import pytest

from research_workbench.operations import OPERATIONS, WITHHELD, open_session, validate_operations

pytest.importorskip("fastapi", reason="the HTTP service needs the web extra")
pytest.importorskip("httpx", reason="the HTTP tests need httpx")

from fastapi.testclient import TestClient  # noqa: E402

from research_workbench.api import create_app  # noqa: E402


@pytest.fixture
def client(workspace):
    app = create_app(workspace)
    # The test client presents a loopback address so the middleware lets it through.
    with TestClient(app, client=("127.0.0.1", 50000)) as test_client:
        yield test_client


def test_operation_metadata_is_consistent():
    validate_operations()
    for operation in OPERATIONS:
        assert operation.risk_level in {"low", "medium", "high"}
        assert operation.permissions
        assert operation.side_effects
        assert operation.description


def test_operations_list_matches_the_shared_set(client):
    response = client.get("/api/operations")
    assert response.status_code == 200
    listed = {item["name"]: item for item in response.json()}
    assert set(listed) == {operation.name for operation in OPERATIONS}
    assert listed["invalidate"]["risk_level"] == "medium"
    assert listed["workspace_describe"]["side_effects"] == "none"


def test_no_withheld_operation_is_exposed(client):
    listed = {item["name"] for item in client.get("/api/operations").json()}
    for withheld in WITHHELD:
        assert withheld not in listed


def test_operation_runs_over_http(client):
    response = client.post("/api/operations/workspace_describe", json={})
    assert response.status_code == 200
    payload = json.loads(response.json()["result"])
    assert payload["workspace_id"] == "test-workspace"


def test_unknown_operation_is_404(client):
    assert client.post("/api/operations/does_not_exist", json={}).status_code == 404


def test_approval_endpoint_is_absent(client):
    response = client.post("/api/operations/review_approve", json={"artifact_id": "x"})
    assert response.status_code == 404
    assert "human-only" in response.json()["detail"]


def test_non_loopback_client_is_refused(workspace):
    app = create_app(workspace)
    with TestClient(app, client=("10.1.2.3", 50000)) as remote:
        response = remote.get("/api/operations")
    assert response.status_code == 403


def test_binding_a_remote_host_is_refused(workspace):
    from research_workbench.api import serve
    from research_workbench.errors import ValidationError

    with pytest.raises(ValidationError) as error:
        serve(workspace, None, host="0.0.0.0", port=0)
    assert "loopback-only" in str(error.value)


def test_invalid_arguments_return_400(client):
    response = client.post("/api/operations/object_show", json={"object_id": "missing"})
    assert response.status_code in {400, 409}


def test_knowledge_endpoint_writes_into_the_workspace(client, workspace):
    with open_session(workspace, None) as session:
        session.registry.create("reference", {"id": "ref-1", "title": "Paper",
                                              "created_by": "t", "doi": "10.1/x",
                                              "limitations": []}, "t")
    response = client.post("/api/operations/knowledge_card", json={"reference_id": "ref-1"})
    assert response.status_code == 200
    assert (workspace.root / "knowledge" / "card-ref-1.md").is_file()


def test_operations_list_exposes_parameter_names(client):
    listed = {item["name"]: item for item in client.get("/api/operations").json()}
    names = [p["name"] for p in listed["object_show"]["parameters"]]
    assert names == ["object_id"]
    assert listed["object_show"]["parameters"][0]["required"] is True
    assert listed["object_list"]["parameters"][1]["required"] is False


def test_the_page_is_served_and_says_approval_is_not_here(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Research Workbench" in response.text
    assert "审批与发布须在命令行由人完成" in response.text
    assert "/api/operations" in response.text
