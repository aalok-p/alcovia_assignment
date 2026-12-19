def logs(result):
    return [entry["log_id"] for entry in result["data"]["entries"]]

def test_inclusive(call):
    result = call(
        "get_progress", "C02", "coach", student_id="ST003",
        **{"from": "2026-11-06", "to": "2026-11-06"}
    )
    assert logs(result) == ["L009"]

def test_from_only(call):
    result = call("get_progress", "C02", "coach", student_id="ST003", **{"from": "2026-11-26"})
    assert logs(result) == ["L012"]

def test_to_only(call):
    result = call("get_progress", "C02", "coach", student_id="ST003", to="2026-11-06")
    assert set(logs(result)) == {"L009", "L010"}
    dates = [entry["date"] for entry in result["data"]["entries"]]
    assert dates == sorted(dates)

def test_empty(call):
    result = call("get_progress", "C02", "coach", student_id="ST003", **{"from": "2026-12-01"})
    assert result["ok"] is True
    assert result["data"]["entries"] == []

def test_bad_order(call):
    result = call(
        "get_progress", "P012", "parent", student_id="ST012",
        **{"from": "2026-12-21", "to": "2026-11-01"}
    )
    assert result["error"]["code"] == "invalid_request"

def test_bad_date(call):
    result = call("get_progress", "P012", "parent", student_id="ST012", **{"from": "2026-13-40"})
    assert result["error"]["code"] == "invalid_request"

def test_fields(call):
    entries = call("get_progress", "P012", "parent", student_id="ST012")["data"]["entries"]
    assert entries
    for entry in entries:
        assert set(entry) == {"log_id", "student_id", "date", "text"}
