def sessions(result):
    return [session["session_id"] for session in result["data"]["sessions"]]

def test_cancelled(call):
    upcoming = call("list_sessions", "P005", "parent", student_id="ST004", status="upcoming")
    assert sessions(upcoming) == ["S028"]

def test_omitted(call):
    all_sessions = call("list_sessions", "P005", "parent", student_id="ST004")
    assert "S009" in sessions(all_sessions)

def test_past(call):
    past = call("list_sessions", "P002", "parent", student_id="ST002", status="past")
    assert sessions(past) == ["S019", "S006", "S017", "S018"]
    starts = [session["start"] for session in past["data"]["sessions"]]
    assert starts == sorted(starts)

def test_bad_status(call):
    result = call("list_sessions", "P002", "parent", student_id="ST002", status="scheduled")
    assert result["error"]["code"] == "invalid_request"

def test_status_type(call):
    result = call("list_sessions", "P002", "parent", student_id="ST002", status=5)
    assert result["error"]["code"] == "invalid_request"

def test_forbidden(call):
    result = call("list_sessions", "P001", "parent", student_id="ST002")
    assert result["error"]["code"] == "forbidden"
