import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.tools import TOOLS

EXPECTED_TOOLS = {
    "list_students",
    "get_roadmap",
    "list_sessions",
    "get_progress",
    "search_faqs",
    "reschedule_session",
    "escalate_to_coach",
    "log_feedback",
}

def test_catalogue(client):
    assert client.get("/health").json() == {"status": "ok"}
    tools = client.get("/tools").json()["tools"]
    assert {tool["name"] for tool in tools} == EXPECTED_TOOLS
    for tool in tools:
        assert set(tool) == {"name", "description", "input_schema"}
        assert len(tool["description"]) >= 120
        schema = tool["input_schema"]
        assert schema["type"] == "object"
        assert isinstance(schema["properties"], dict)
        for name in schema.get("required", []):
            assert name in schema["properties"]
        for spec in schema["properties"].values():
            assert spec["type"] == "string"
            assert spec["description"]

def test_descriptions(client):
    tools = {tool["name"]: tool for tool in client.get("/tools").json()["tools"]}
    sessions = tools["list_sessions"]["description"]
    reschedule = tools["reschedule_session"]["description"]
    assert "past" in sessions and "before now" in sessions
    assert "12 hours" in reschedule
    assert "calendar month" in reschedule
    assert "30 December to 3 January" in reschedule

def test_envelopes(call):
    success = call("list_students", "P001", "parent")
    assert set(success) == {"ok", "data"}
    assert success["ok"] is True

    failure = call("list_students", "ST999", "teen")
    assert set(failure) == {"ok", "error"}
    assert failure["ok"] is False
    assert set(failure["error"]) == {"code", "message"}
    assert failure["error"]["code"] == "not_found"
    assert failure["error"]["message"]

def test_status(client):
    bad_caller = client.post(
        "/tools/list_students",
        json={"caller_id": "ST999", "role": "teen", "args": {}}
    )
    unknown_tool = client.post("/tools/nope", json={})
    assert bad_caller.status_code == 200
    assert unknown_tool.status_code == 200
    assert bad_caller.json()["error"]["code"] == "not_found"
    assert unknown_tool.json()["error"]["code"] == "not_found"

def test_unknown_tool(client):
    response = client.post("/tools/nope", content=b"{not json")
    assert response.status_code == 200
    assert response.json()["error"]["code"] == "not_found"

def test_broken_json(client):
    response = client.post("/tools/list_students", content=b"{not json")
    assert response.status_code == 200
    assert response.json()["error"]["code"] == "invalid_request"

@pytest.mark.parametrize("payload", [
    [],
    None,
    {"caller_id": "ST001", "args": {}},
    {"caller_id": "ST001", "role": "admin", "args": {}},
    {"caller_id": "ST001", "role": "teen", "args": []},
    {"caller_id": "ST001", "role": "teen", "args": None},
    {"caller_id": "   ", "role": "teen", "args": {}},
    {"caller_id": 123, "role": "teen", "args": {}},
    {"role": "teen", "args": {}},
])
def test_bad_payloads(client, payload):
    response = client.post("/tools/list_students", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is False
    assert body["error"]["code"] == "invalid_request"

def test_extra_fields(client):
    response = client.post(
        "/tools/list_students",
        json={"caller_id": "ST001", "role": "teen", "args": {}, "extra": "ignored"}
    )
    assert response.json()["ok"] is True

def test_crash(client, monkeypatch):
    def boom(caller_id, role, args):
        raise RuntimeError("secret internal detail")

    monkeypatch.setattr(TOOLS["list_students"], "run", boom)
    with TestClient(app, raise_server_exceptions=False) as tolerant:
        response = tolerant.post(
            "/tools/list_students",
            json={"caller_id": "ST001", "role": "teen", "args": {}}
        )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is False
    assert body["error"]["code"] == "invalid_request"
    assert "secret internal detail" not in response.text
    assert "Traceback" not in response.text
