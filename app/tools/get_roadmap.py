from app.data import clean_id, dataset
from app.errors import invalid_request, not_found

definition = {
    "name": "get_roadmap",
    "description": (
        "Return a student's roadmap: their goals and each goal's milestones with status "
        "and due date. Returns not_found when the student exists but has no roadmap."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "student_id": {
                "type": "string",
                "description": "Student id, for example ST001."
            }
        },
        "required": ["student_id"]
    }
}

def run(caller_id, role, args):
    student_id = args.get("student_id")
    if not isinstance(student_id, str) or not student_id.strip():
        raise invalid_request("student_id must be a non-empty string.")
    student_id = clean_id(student_id)

    roadmap = dataset()["roadmaps"].get(student_id)
    if roadmap is None:
        raise not_found(f"no roadmap exists for student {student_id}.")

    return {
        "student_id": roadmap["student_id"],
        "updated_at": roadmap["updated_at"],
        "goals": [
            {
                "goal_id": goal["goal_id"],
                "title": goal["title"],
                "milestones": [
                    {
                        "milestone_id": milestone["milestone_id"],
                        "title": milestone["title"],
                        "status": milestone["status"],
                        "due_date": milestone["due_date"]
                    }
                    for milestone in goal["milestones"]
                ]
            }
            for goal in roadmap["goals"]
        ]
    }
