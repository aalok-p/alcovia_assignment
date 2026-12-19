from datetime import datetime

from app.actions import read_actions
from app.data import IST, dataset

def move(call, caller_id, role, session_id, new_datetime):
    return call(
        "reschedule_session", caller_id, role,
        session_id=session_id, new_datetime=new_datetime
    )

def test_reset(client, call):
    assert move(call, "P014", "parent", "S005", "2026-12-28T17:30:00+05:30")["ok"] is True
    assert len(read_actions()) == 1

    assert client.post("/reset").json() == {"ok": True, "data": {"status": "reset"}}
    assert read_actions() == []

    sessions = call("list_sessions", "P014", "parent", student_id="ST014")["data"]["sessions"]
    s005 = [session for session in sessions if session["session_id"] == "S005"][0]
    assert s005["start"] == "2026-12-29T16:30:00+05:30"

def test_ids(client, call):
    # Ids are derived from the action log count; reset clears the log.
    first_task = call("escalate_to_coach", "P001", "parent", student_id="ST001", reason="a")["data"]["task"]
    first_feedback = call("log_feedback", "ST010", "teen", student_id="ST010", text="b")["data"]["feedback"]
    assert first_task["task_id"] == "T-0001"
    assert first_feedback["feedback_id"] == "FB-0001"

    client.post("/reset")
    second_task = call("escalate_to_coach", "P001", "parent", student_id="ST001", reason="c")["data"]["task"]
    second_feedback = call("log_feedback", "ST010", "teen", student_id="ST010", text="d")["data"]["feedback"]
    assert second_task["task_id"] == "T-0001"
    assert second_feedback["feedback_id"] == "FB-0001"

def test_duplicate(client, call):
    # No idempotency key: repeating the same move counts each time.
    when = "2026-12-28T17:30:00+05:30"
    assert move(call, "P014", "parent", "S005", when)["ok"] is True
    assert move(call, "P014", "parent", "S005", when)["ok"] is True
    assert move(call, "P014", "parent", "S005", "2026-12-27T17:30:00+05:30")["ok"] is True
    blocked = move(call, "P014", "parent", "S005", "2026-12-23T17:30:00+05:30")
    assert blocked["error"]["code"] == "invalid_request"
    assert len(read_actions()) == 3

def test_clock(call):
    upcoming_before = call("list_sessions", "P014", "parent", student_id="ST014", status="upcoming")
    assert "S005" in [session["session_id"] for session in upcoming_before["data"]["sessions"]]

    moved = move(call, "P014", "parent", "S005", "2026-12-21T10:30:00+05:30")
    assert moved["ok"] is True

    upcoming_before_clock = call("list_sessions", "P014", "parent", student_id="ST014", status="upcoming")
    assert "S005" in [session["session_id"] for session in upcoming_before_clock["data"]["sessions"]]

    # Simulate the clock moving past the new start: filters are derived from now.
    dataset()["now"] = datetime(2026, 12, 21, 10, 31, tzinfo=IST)
    upcoming_after = call("list_sessions", "P014", "parent", student_id="ST014", status="upcoming")
    past_after = call("list_sessions", "P014", "parent", student_id="ST014", status="past")
    assert "S005" not in [session["session_id"] for session in upcoming_after["data"]["sessions"]]
    s005 = [session for session in past_after["data"]["sessions"] if session["session_id"] == "S005"][0]
    assert s005["start"] == "2026-12-21T10:30:00+05:30"
    assert s005["status"] == "scheduled"

def test_audit(client, call):
    call("escalate_to_coach", "P001", "parent", student_id="ST001", reason="first")
    assert len(read_actions()) == 1
    client.post("/reset")
    assert read_actions() == []
    again = call("escalate_to_coach", "P001", "parent", student_id="ST001", reason="second")
    assert again["data"]["task"]["task_id"] == "T-0001"
