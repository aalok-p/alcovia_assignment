from datetime import datetime

from app.data import clean_id, dataset
from app.errors import invalid_request

definition = {
    "name": "list_sessions",
    "description": (
        "List a student's sessions, earliest first. Pass status 'upcoming' for scheduled "
        "sessions that have not started yet, 'past' for any session whose start is before "
        "now (including a session still marked scheduled after its date passed), or omit "
        "it for all sessions. Times are IST."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "student_id": {
                "type": "string",
                "description": "Student id, for example ST001."
            },
            "status": {
                "type": "string",
                "enum": ["upcoming", "past"],
                "description": "Optional filter: upcoming or past. Omit for all sessions."
            }
        },
        "required": ["student_id"]
    }
}

def session_view(session):
    return {
        "session_id": session["session_id"],
        "student_id": session["student_id"],
        "type": session["type"],
        "mentor_name": session["mentor_name"],
        "start": session["start"],
        "duration_min": session["duration_min"],
        "status": session["status"],
        "summary": session.get("summary_for_family") or None
    }

def run(caller_id, role, args):
    student_id = args.get("student_id")
    if not isinstance(student_id, str) or not student_id.strip():
        raise invalid_request("student_id must be a non-empty string.")
    status = args.get("status")
    if status is not None and status not in ("upcoming", "past"):
        raise invalid_request("status must be upcoming, past or omitted.")

    data = dataset()
    student_id = clean_id(student_id)
    sessions = [s for s in data["sessions"] if s["student_id"] == student_id]

    if status == "upcoming":
        sessions = [
            s for s in sessions
            if s["status"] == "scheduled" and datetime.fromisoformat(s["start"]) >= data["now"]
        ]
    elif status == "past":
        sessions = [
            s for s in sessions
            if datetime.fromisoformat(s["start"]) < data["now"]
        ]

    sessions.sort(key=lambda s: datetime.fromisoformat(s["start"]))
    return {"sessions": [session_view(s) for s in sessions]}
