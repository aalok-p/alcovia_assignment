from app.actions import log_action, next_action_id
from app.data import clean_id
from app.errors import invalid_request

definition = {
    "name": "log_feedback",
    "description": (
        "Record feedback or a complaint about the programme from a student. text is the "
        "message to record; student_id is the student it is about. Returns the new "
        "feedback id. Teens can log feedback only for themselves."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "student_id": {
                "type": "string",
                "description": "Student id, for example ST010."
            },
            "text": {
                "type": "string",
                "description": "The feedback or complaint message."
            }
        },
        "required": ["student_id", "text"]
    }
}

def run(caller_id, role, args):
    student_id = args.get("student_id")
    if not isinstance(student_id, str) or not student_id.strip():
        raise invalid_request("student_id must be a non-empty string.")
    text = args.get("text")
    if not isinstance(text, str) or not text.strip():
        raise invalid_request("text must be a non-empty string.")

    student_id = clean_id(student_id)
    feedback_id = next_action_id("log_feedback", "FB")
    feedback = {
        "feedback_id": feedback_id,
        "student_id": student_id
    }
    log_action("log_feedback", {
        **feedback,
        "text": text.strip(),
        "caller_id": caller_id,
        "role": role
    })
    return {"feedback": feedback}
