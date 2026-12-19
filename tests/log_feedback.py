import pytest

from app.actions import read_actions

def feedback(call, caller_id, role, **args):
    return call("log_feedback", caller_id, role, **args)

def test_ids(call):
    first = feedback(call, "ST010", "teen", student_id="ST010", text="a")["data"]["feedback"]
    second = feedback(call, "P004", "parent", student_id="ST006", text="b")["data"]["feedback"]
    assert first["feedback_id"] == "FB-0001"
    assert second["feedback_id"] == "FB-0002"
    assert set(first) == {"feedback_id", "student_id"}

def test_teen(call):
    assert feedback(call, "ST010", "teen", student_id="ST010", text="ok")["ok"] is True
    other = feedback(call, "ST010", "teen", student_id="ST009", text="no")
    assert other["error"]["code"] == "forbidden"

def test_scope(call):
    assert feedback(call, "P004", "parent", student_id="ST006", text="ok")["ok"] is True
    assert feedback(call, "C02", "coach", student_id="ST009", text="ok")["ok"] is True
    assert feedback(call, "P001", "parent", student_id="ST010", text="no")["error"]["code"] == "forbidden"
    assert feedback(call, "C01", "coach", student_id="ST010", text="no")["error"]["code"] == "forbidden"

def test_unknown(call):
    result = feedback(call, "C01", "coach", student_id="ST999", text="x")
    assert result["error"]["code"] == "not_found"

@pytest.mark.parametrize("text", [None, "", "   ", 5])
def test_bad_text(call, text):
    result = feedback(call, "ST010", "teen", student_id="ST010", text=text)
    assert result["error"]["code"] == "invalid_request"

def test_no_student(call):
    result = feedback(call, "ST010", "teen", text="x")
    assert result["error"]["code"] == "invalid_request"

def test_logged(call):
    feedback(call, "ST010", "teen", student_id="ST010", text="  too fast  ")
    entry = read_actions()[0]
    assert entry["action"] == "log_feedback"
    assert entry["details"]["text"] == "too fast"
    assert entry["details"]["caller_id"] == "ST010"
    assert entry["details"]["role"] == "teen"

def test_schedule(call):
    before = call("list_sessions", "ST010", "teen", student_id="ST010")["data"]["sessions"]
    feedback(call, "ST010", "teen", student_id="ST010", text="ok")
    after = call("list_sessions", "ST010", "teen", student_id="ST010")["data"]["sessions"]
    assert before == after
