import pytest

from app.actions import read_actions

TOOLS = [
    "list_students",
    "get_roadmap",
    "list_sessions",
    "get_progress",
    "search_faqs",
    "reschedule_session",
    "escalate_to_coach",
    "log_feedback",
]

BAD_PAYLOADS = [
    {"caller_id": "ST001", "role": "teen", "args": {}},
    {"caller_id": "ST001", "role": "coach", "args": {}},
    {"caller_id": "ST001", "role": "teen", "args": None},
    {"caller_id": "ST001", "role": "teen", "args": []},
    {"caller_id": "ST999", "role": "teen", "args": {}},
]

@pytest.mark.parametrize("tool", TOOLS)
def test_no_5xx(client, tool):
    for payload in BAD_PAYLOADS:
        response = client.post(f"/tools/{tool}", json=payload)
        assert response.status_code == 200
        body = response.json()
        assert body["ok"] in (True, False)
        if body["ok"]:
            assert "data" in body
        else:
            assert body["error"]["code"] in {
                "forbidden", "not_found", "invalid_request", "needs_clarification"
            }
            assert body["error"]["message"]

    response = client.post(f"/tools/{tool}", content=b"{broken")
    assert response.status_code == 200
    assert response.json()["ok"] is False

def test_unicode(call):
    text = "  too fast, needs Hindi support - कृपया धीरे बोलें  " + "x" * 500
    result = call("log_feedback", "ST010", "teen", student_id="ST010", text=text)
    assert result["ok"] is True
    stored = read_actions()[0]["details"]["text"]
    assert stored == text.strip()
    assert stored.endswith("x" * 500)

def test_unknown_session(call):
    result = call(
        "reschedule_session", "P014", "parent",
        session_id="S999", new_datetime="2026-12-27T17:30:00+05:30"
    )
    assert result["ok"] is False
    assert result["error"]["code"] == "not_found"

def test_bad_session(call):
    result = call(
        "reschedule_session", "P014", "parent",
        session_id=5, new_datetime="2026-12-27T17:30:00+05:30"
    )
    assert result["error"]["code"] == "invalid_request"
