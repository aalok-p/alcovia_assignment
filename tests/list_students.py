def ids(result):
    return {student["student_id"] for student in result["data"]["students"]}

def test_teen(call):
    result = call("list_students", "ST001", "teen")
    assert [student["student_id"] for student in result["data"]["students"]] == ["ST001"]

def test_parent(call):
    assert ids(call("list_students", "P004", "parent")) == {"ST005", "ST006"}

def test_coach(call):
    students = call("list_students", "C03", "coach")["data"]["students"]
    assert {student["student_id"] for student in students} == {
        "ST004", "ST007", "ST010", "ST013", "ST015"
    }
    paused = [student for student in students if student["student_id"] == "ST013"][0]
    assert paused["status"] == "paused"

def test_name(call):
    assert ids(call("list_students", "C01", "coach", name="KA")) == {"ST002", "ST005"}

def test_blank_name(call):
    assert len(call("list_students", "C03", "coach", name="   ")["data"]["students"]) == 5

def test_name_type(call):
    result = call("list_students", "C01", "coach", name=5)
    assert result["error"]["code"] == "invalid_request"

def test_fields(call):
    students = call("list_students", "C01", "coach")["data"]["students"]
    for student in students:
        assert set(student) == {"student_id", "name", "grade", "coach_id", "status"}
