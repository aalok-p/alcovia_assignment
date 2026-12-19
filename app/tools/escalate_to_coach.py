from app.actions import log_action, next_action_id
from app.data import clean_id, dataset
from app.errors import forbidden, invalid_request

definition = {
    "name": "escalate_to_coach",
    "description": (
        "Create a task for the student's coach, for example to change a mentor or flag "
        "a concern the coach should follow up. Use this when the caller asks for "
        "something only a coach can handle; it records the task and does not notify "
        "anyone directly. student_id and reason are required; summary is optional "
        "context. Parents may escalate for linked children and coaches for assigned "
        "students; teens get forbidden. Returns task_id, student_id, coach_id and reason."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "student_id": {
                "type": "string",
                "description": "Student id, for example ST009."
            },
            "reason": {
                "type": "string",
                "description": "Short reason for the escalation, for example mentor_change or progress_concern."
            },
            "summary": {
                "type": "string",
                "description": "Optional context for the coach."
            }
        },
        "required": ["student_id", "reason"]
    }
}

def run(caller_id, role, args):
    if role == "teen":
        raise forbidden("only parents and coaches can escalate to a coach.")
    student_id = args.get("student_id")
    if not isinstance(student_id, str) or not student_id.strip():
        raise invalid_request("student_id must be a non-empty string.")
    reason = args.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        raise invalid_request("reason must be a non-empty string.")
    summary = args.get("summary")
    if summary is not None and not isinstance(summary, str):
        raise invalid_request("summary must be a string.")

    student_id = clean_id(student_id)
    coach_id = dataset()["students"][student_id]["coach_id"]
    task_id = next_action_id("escalate_to_coach", "T")
    task = {
        "task_id": task_id,
        "student_id": student_id,
        "coach_id": coach_id,
        "reason": reason.strip()
    }
    log_action("escalate_to_coach", {
        **task,
        "summary": summary.strip() if summary else "",
        "caller_id": caller_id,
        "role": role
    })
    return {"task": task}
