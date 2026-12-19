from app.data import clean_id, dataset
from app.errors import invalid_request

definition = {
    "name": "list_students",
    "description": (
        "List the students the caller is allowed to act for: a teen's own record, "
        "a parent's linked children, or a coach's assigned students. Optionally "
        "filter by a case-insensitive part of the student's name."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "Optional part of a student name to filter by."
            }
        },
        "required": []
    }
}

def student_summary(student):
    return {
        "student_id": student["student_id"],
        "name": student["name"],
        "grade": student["grade"],
        "coach_id": student["coach_id"],
        "status": student["status"]
    }

def run(caller_id, role, args):
    data = dataset()
    caller = clean_id(caller_id)
    name = args.get("name")
    if name is not None and not isinstance(name, str):
        raise invalid_request("name must be a string.")

    if role == "teen":
        students = [data["students"][caller]]
    else:
        index = data["parents"] if role == "parent" else data["coaches"]
        students = [data["students"][sid] for sid in index[caller]["student_ids"]]

    if name and name.strip():
        needle = name.strip().lower()
        students = [s for s in students if needle in s["name"].lower()]

    return {"students": [student_summary(s) for s in students]}
