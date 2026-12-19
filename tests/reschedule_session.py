import pytest

from app.actions import read_actions

def move(call, caller_id, role, session_id, new_datetime):
    return call(
        "reschedule_session", caller_id, role,
        session_id=session_id, new_datetime=new_datetime
    )

def test_visible(client, call):
    result = move(call, "P014", "parent", "S005", "2026-12-28T17:30:00+05:30")
    assert result["ok"] is True
    assert result["data"]["session"]["start"] == "2026-12-28T17:30:00+05:30"

    sessions = call("list_sessions", "P014", "parent", student_id="ST014")["data"]["sessions"]
    s005 = [session for session in sessions if session["session_id"] == "S005"][0]
    assert s005["start"] == "2026-12-28T17:30:00+05:30"

def test_logged(client, call):
    move(call, "P014", "parent", "S005", "2026-12-28T17:30:00+05:30")
    entry = read_actions()[0]
    assert entry["action"] == "reschedule_session"
    assert entry["timestamp"] == "2026-12-21T10:00:00+05:30"
    details = entry["details"]
    assert details["session_id"] == "S005"
    assert details["student_id"] == "ST014"
    assert details["previous_start"] == "2026-12-29T16:30:00+05:30"
    assert details["new_start"] == "2026-12-28T17:30:00+05:30"
    assert details["caller_id"] == "P014"
    assert details["role"] == "parent"

def test_notice(call):
    result = move(call, "P008", "parent", "S007", "2026-12-27T17:30:00+05:30")
    assert result["error"]["code"] == "invalid_request"

def test_allowed_notice(call):
    result = move(call, "ST001", "teen", "S001", "2027-01-06T17:00:00+05:30")
    assert result["ok"] is True

def test_overlap(call):
    result = move(call, "P014", "parent", "S005", "2026-12-26T18:30:00+05:30")
    assert result["error"]["code"] == "invalid_request"

def test_touching(call):
    result = move(call, "P014", "parent", "S005", "2026-12-26T18:45:00+05:30")
    assert result["ok"] is True

@pytest.mark.parametrize("new_datetime", [
    "2026-12-30T00:00:00+05:30",
    "2027-01-03T23:00:00+05:30",
    "2026-12-29T23:40:00+05:30",
])
def test_winter(client, call, new_datetime):
    result = move(call, "ST001", "teen", "S016", new_datetime)
    assert result["error"]["code"] == "invalid_request"

@pytest.mark.parametrize("new_datetime", [
    "2026-12-29T19:00:00+05:30",
    "2027-01-04T00:30:00+05:30",
])
def test_outside_winter(client, call, new_datetime):
    result = move(call, "ST001", "teen", "S016", new_datetime)
    assert result["ok"] is True
    assert result["data"]["session"]["start"] == new_datetime

def test_limit(client, call):
    times = [
        "2026-12-27T17:30:00+05:30",
        "2026-12-28T17:30:00+05:30",
        "2026-12-29T17:30:00+05:30",
    ]
    for when in times:
        assert move(call, "P014", "parent", "S005", when)["ok"] is True

    fourth = move(call, "P014", "parent", "S005", "2026-12-23T17:30:00+05:30")
    assert fourth["error"]["code"] == "invalid_request"

    client.post("/reset")
    after_reset = move(call, "P014", "parent", "S005", "2026-12-23T17:30:00+05:30")
    assert after_reset["ok"] is True

def test_per_student(call):
    times = [
        "2026-12-27T17:30:00+05:30",
        "2026-12-28T17:30:00+05:30",
        "2026-12-29T17:30:00+05:30",
    ]
    for when in times:
        assert move(call, "P014", "parent", "S005", when)["ok"] is True
    assert move(call, "ST001", "teen", "S016", "2027-01-04T17:30:00+05:30")["ok"] is True

def test_closed(call):
    completed = move(call, "P001", "parent", "S015", "2026-12-27T17:30:00+05:30")
    cancelled = move(call, "P005", "parent", "S009", "2026-12-27T17:30:00+05:30")
    assert completed["error"]["code"] == "invalid_request"
    assert cancelled["error"]["code"] == "invalid_request"

def test_unknown(call):
    result = move(call, "P014", "parent", "S999", "2026-12-27T17:30:00+05:30")
    assert result["error"]["code"] == "not_found"

@pytest.mark.parametrize("new_datetime", [
    "2026-12-28T17:30:00",
    "not-a-date",
    "",
    "2026-12-01T17:30:00+05:30",
    5,
])
def test_bad_datetime(call, new_datetime):
    result = move(call, "P014", "parent", "S005", new_datetime)
    assert result["error"]["code"] == "invalid_request"

def test_utc(call):
    result = move(call, "P014", "parent", "S005", "2026-12-28T12:00:00Z")
    assert result["ok"] is True
    assert result["data"]["session"]["start"] == "2026-12-28T17:30:00+05:30"

def test_permissions(call):
    for caller_id, role in (("P001", "parent"), ("C01", "coach"), ("ST001", "teen")):
        denied = move(call, caller_id, role, "S005", "2026-12-27T17:30:00+05:30")
        assert denied["error"]["code"] == "forbidden"

    for caller_id, role, when in (
        ("ST014", "teen", "2026-12-27T17:30:00+05:30"),
        ("P014", "parent", "2026-12-28T17:30:00+05:30"),
        ("C02", "coach", "2026-12-29T17:30:00+05:30"),
    ):
        assert move(call, caller_id, role, "S005", when)["ok"] is True
