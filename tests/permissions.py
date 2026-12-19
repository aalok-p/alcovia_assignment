def denied(result, code):
    assert result["ok"] is False
    assert result["error"]["code"] == code
    assert "data" not in result

def test_teen(call):
    assert call("get_progress", "ST001", "teen", student_id="ST001")["ok"] is True
    denied(call("get_progress", "ST001", "teen", student_id="ST002"), "forbidden")
    denied(call("get_progress", "ST001", "teen", student_id="ST999"), "not_found")
    denied(call("list_students", "P001", "teen"), "not_found")

def test_parent(call):
    assert call("list_students", "P001", "parent")["ok"] is True
    denied(call("get_progress", "P001", "parent", student_id="ST002"), "forbidden")
    denied(call("get_progress", "P001", "parent", student_id="ST999"), "not_found")
    denied(call("list_students", "P999", "parent"), "not_found")

def test_coach(call):
    assert call("list_students", "C02", "coach")["ok"] is True
    assert call("get_progress", "C02", "coach", student_id="ST009")["ok"] is True
    denied(call("get_progress", "C01", "coach", student_id="ST009"), "forbidden")
    denied(call("get_progress", "C01", "coach", student_id="ST999"), "not_found")
    denied(call("list_students", "C99", "coach"), "not_found")

def test_role(call):
    denied(call("list_students", "ST001", "coach"), "not_found")
    denied(call("list_students", "C01", "parent"), "not_found")
    denied(call("list_students", "P001", "teen"), "not_found")

def test_oracle(call):
    # Out-of-scope existing ids return forbidden; unknown ids return not_found.
    existing = call("get_roadmap", "P001", "parent", student_id="ST002")
    unknown = call("get_roadmap", "P001", "parent", student_id="ST999")
    denied(existing, "forbidden")
    denied(unknown, "not_found")

def test_faq_caller(call):
    denied(call("search_faqs", "P999", "parent", query="refund"), "not_found")
    denied(call("search_faqs", "ST999", "teen", query="refund"), "not_found")
    denied(call("search_faqs", "C99", "coach", query="refund"), "not_found")
