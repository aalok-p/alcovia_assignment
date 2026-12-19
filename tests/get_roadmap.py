def test_lowercase(call):
    result = call("get_roadmap", "ST001", "teen", student_id="st001")
    assert result["ok"] is True
    assert result["data"]["student_id"] == "ST001"
    assert result["data"]["goals"]

def test_fields(call):
    roadmap = call("get_roadmap", "ST001", "teen", student_id="ST001")["data"]
    assert set(roadmap) == {"student_id", "updated_at", "goals"}
    for goal in roadmap["goals"]:
        assert set(goal) == {"goal_id", "title", "milestones"}
        assert goal["milestones"]
        for milestone in goal["milestones"]:
            assert set(milestone) == {"milestone_id", "title", "status", "due_date"}

def test_parent(call):
    result = call("get_roadmap", "P012", "parent", student_id="ST012")
    assert result["ok"] is True

def test_forbidden(call):
    result = call("get_roadmap", "P001", "parent", student_id="ST002")
    assert result["error"]["code"] == "forbidden"

def test_bad_id(call):
    assert call("get_roadmap", "ST001", "teen", student_id=5)["error"]["code"] == "invalid_request"
    assert call("get_roadmap", "ST001", "teen", student_id="   ")["error"]["code"] == "invalid_request"
