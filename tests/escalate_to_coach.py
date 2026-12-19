import pytest

from app.actions import read_actions

def escalate(call, caller_id, role, **args):
    return call("escalate_to_coach", caller_id, role, **args)

def test_ids(call):
    first = escalate(call, "P001", "parent", student_id="ST001", reason="a")["data"]["task"]
    second = escalate(call, "P009", "parent", student_id="ST009", reason="b")["data"]["task"]
    assert first["task_id"] == "T-0001"
    assert second["task_id"] == "T-0002"

def test_fields(call):
    task = escalate(call, "P009", "parent", student_id="ST009", reason="mentor_change")["data"]["task"]
    assert set(task) == {"task_id", "student_id", "coach_id", "reason"}
    assert task["coach_id"] == "C02"
    assert task["reason"] == "mentor_change"

def test_allowed(call):
    assert escalate(call, "P009", "parent", student_id="ST009", reason="mentor_change")["ok"] is True
    assert escalate(call, "C02", "coach", student_id="ST009", reason="mentor_change")["ok"] is True

def test_teen(call):
    result = escalate(call, "ST009", "teen", student_id="ST009", reason="mentor_change")
    assert result["error"]["code"] == "forbidden"

def test_scope(call):
    parent = escalate(call, "P001", "parent", student_id="ST009", reason="x")
    coach = escalate(call, "C01", "coach", student_id="ST009", reason="x")
    assert parent["error"]["code"] == "forbidden"
    assert coach["error"]["code"] == "forbidden"

def test_unknown(call):
    result = escalate(call, "C01", "coach", student_id="ST999", reason="x")
    assert result["error"]["code"] == "not_found"

@pytest.mark.parametrize("reason", [None, "", "   ", 5])
def test_bad_reason(call, reason):
    result = escalate(call, "P001", "parent", student_id="ST001", reason=reason)
    assert result["error"]["code"] == "invalid_request"

def test_blank_student(call):
    assert escalate(call, "P001", "parent", reason="x")["error"]["code"] == "invalid_request"
    assert escalate(call, "P001", "parent", student_id="  ", reason="x")["error"]["code"] == "invalid_request"

def test_bad_summary(call):
    result = escalate(call, "P001", "parent", student_id="ST001", reason="x", summary=5)
    assert result["error"]["code"] == "invalid_request"

def test_summary_log(call):
    result = escalate(
        call, "P009", "parent", student_id="ST009",
        reason="  mentor_change  ", summary="  prefers evenings  "
    )
    task = result["data"]["task"]
    assert task["reason"] == "mentor_change"
    assert "summary" not in task
    entry = read_actions()[0]
    assert entry["details"]["summary"] == "prefers evenings"
    assert entry["details"]["caller_id"] == "P009"
    assert entry["details"]["role"] == "parent"
    assert entry["details"]["coach_id"] == "C02"
