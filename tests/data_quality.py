import re

def faqs(result):
    return [entry["faq_id"] for entry in result["data"]["results"]]

def test_duplicate(call):
    sessions = call("list_sessions", "P012", "parent", student_id="ST012")["data"]["sessions"]
    ids = [session["session_id"] for session in sessions]
    assert ids.count("S057") == 1
    assert len(ids) == len(set(ids))

def test_utc(call):
    sessions = call("list_sessions", "C03", "coach", student_id="ST007", status="upcoming")["data"]["sessions"]
    s007 = [session for session in sessions if session["session_id"] == "S007"][0]
    assert s007["start"] == "2026-12-21T11:30:00+05:30"

def test_stale(call):
    upcoming = call("list_sessions", "P002", "parent", student_id="ST002", status="upcoming")["data"]["sessions"]
    past = call("list_sessions", "P002", "parent", student_id="ST002", status="past")["data"]["sessions"]
    assert "S006" not in [session["session_id"] for session in upcoming]
    s006 = [session for session in past if session["session_id"] == "S006"][0]
    assert s006["status"] == "scheduled"
    assert s006["summary"] == "Worked on talk structure."

def test_lowercase(call):
    students = call("list_students", "st001", "teen")["data"]["students"]
    assert [student["student_id"] for student in students] == ["ST001"]

    children = call("list_students", "p001", "parent")["data"]["students"]
    assert {student["student_id"] for student in children} == {"ST001"}

    entries = call("get_progress", "C02", "coach", student_id="st003")["data"]["entries"]
    assert {entry["student_id"] for entry in entries} == {"ST003"}

def test_slash_dates(call):
    expected = [
        ("P002", "parent", "ST002", "L006", "2026-12-17"),
        ("P004", "parent", "ST006", "L023", "2026-12-07"),
        ("P011", "parent", "ST011", "L042", "2026-11-09"),
    ]
    for caller_id, role, student_id, log_id, date in expected:
        entries = call("get_progress", caller_id, role, student_id=student_id)["data"]["entries"]
        entry = [item for item in entries if item["log_id"] == log_id][0]
        assert entry["date"] == date
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", entry["date"])

def test_no_roadmap(call):
    roadmap = call("get_roadmap", "P015", "parent", student_id="ST015")
    assert roadmap["error"]["code"] == "not_found"

    progress = call("get_progress", "P015", "parent", student_id="ST015")
    assert progress["ok"] is True
    assert progress["data"]["entries"] == []

def test_null_notes(call):
    for caller_id, role in (("ST009", "teen"), ("P009", "parent"), ("C02", "coach")):
        sessions = call("list_sessions", caller_id, role, student_id="ST009")["data"]["sessions"]
        s011 = [session for session in sessions if session["session_id"] == "S011"][0]
        assert s011["summary"] is None
        for session in sessions:
            assert set(session) == {
                "session_id", "student_id", "type", "mentor_name",
                "start", "duration_min", "status", "summary"
            }

def test_internal(call):
    for caller_id, role in (("ST004", "teen"), ("P001", "parent")):
        assert "F020" not in faqs(call("search_faqs", caller_id, role, query="retention discount"))
        assert "F021" not in faqs(call("search_faqs", caller_id, role, query="escalation SLA"))

    assert faqs(call("search_faqs", "C03", "coach", query="retention discount")) == ["F020"]
    assert faqs(call("search_faqs", "C03", "coach", query="escalation SLA")) == ["F021"]
