from datetime import datetime, timedelta

from app.actions import log_action, reschedules_in_month
from app.data import IST, clean_id, dataset
from app.errors import invalid_request, not_found
from app.tools.list_sessions import session_view

definition = {
    "name": "reschedule_session",
    "description": (
        "Move one scheduled session to a new start time and return the updated session; "
        "the change is visible to later calls. Use list_sessions first to get the "
        "session_id and current start. session_id and new_datetime are required, and "
        "new_datetime must be an ISO timestamp with a timezone. The call returns "
        "invalid_request when the session is not scheduled, starts less than 12 hours "
        "from now (measured from its current start), the student already has 3 "
        "reschedules in the current calendar month, the new time is in the past, falls "
        "inside the winter break (30 December to 3 January inclusive), or overlaps "
        "another scheduled session for the same student. An unknown "
        "session_id returns not_found; a session for a student outside the caller's "
        "scope returns forbidden."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "session_id": {
                "type": "string",
                "description": "Session id to move, for example S005. Get it from list_sessions."
            },
            "new_datetime": {
                "type": "string",
                "description": "New start as an ISO timestamp with timezone, for example 2026-12-28T17:30:00+05:30."
            }
        },
        "required": ["session_id", "new_datetime"]
    }
}

MIN_NOTICE = timedelta(hours=12)
MONTHLY_LIMIT = 3

def parse_new_datetime(value):
    message = (
        "new_datetime must be an ISO timestamp with a timezone, "
        "for example 2026-12-28T17:30:00+05:30."
    )
    if not isinstance(value, str) or not value.strip():
        raise invalid_request(message)
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        raise invalid_request(message)
    if parsed.tzinfo is None:
        raise invalid_request(message)
    return parsed.astimezone(IST)

def winter_break_for(moment):
    year = moment.year - 1 if moment.month == 1 else moment.year
    return datetime(year, 12, 30, tzinfo=IST), datetime(year + 1, 1, 4, tzinfo=IST)

def overlaps(start, duration_min, other_start, other_duration_min):
    end = start + timedelta(minutes=duration_min)
    other_end = other_start + timedelta(minutes=other_duration_min)
    return start < other_end and other_start < end

def scope(args):
    session_id = args.get("session_id")
    if not isinstance(session_id, str) or not session_id.strip():
        return None
    session = dataset()["session_index"].get(clean_id(session_id))
    if session is None:
        return None
    return session["student_id"]

def run(caller_id, role, args):
    session_id = args.get("session_id")
    if not isinstance(session_id, str) or not session_id.strip():
        raise invalid_request("session_id must be a non-empty string.")
    new_start = parse_new_datetime(args.get("new_datetime"))

    data = dataset()
    session = data["session_index"].get(clean_id(session_id))
    if session is None:
        raise not_found(f"no session with id {clean_id(session_id)} exists.")

    if session["status"] != "scheduled":
        raise invalid_request(
            f"session {session['session_id']} is {session['status']} and cannot be rescheduled."
        )

    now = data["now"]
    current_start = datetime.fromisoformat(session["start"]).astimezone(IST)
    if current_start - now < MIN_NOTICE:
        raise invalid_request("sessions can be rescheduled only with at least 12 hours' notice.")

    if new_start <= now:
        raise invalid_request("new_datetime must be in the future.")

    break_start, break_end = winter_break_for(new_start)
    new_end = new_start + timedelta(minutes=session["duration_min"])
    if new_start < break_end and new_end > break_start:
        raise invalid_request(
            "no sessions run from 30 December to 3 January; choose a time outside the winter break."
        )

    student_id = session["student_id"]
    for other in data["sessions"]:
        if other["session_id"] == session["session_id"]:
            continue
        if other["student_id"] != student_id or other["status"] != "scheduled":
            continue
        other_start = datetime.fromisoformat(other["start"])
        if overlaps(new_start, session["duration_min"], other_start, other["duration_min"]):
            raise invalid_request(
                f"student {student_id} already has session {other['session_id']} at that time."
            )

    month_now = now.astimezone(IST)
    if reschedules_in_month(student_id, month_now.year, month_now.month) >= MONTHLY_LIMIT:
        raise invalid_request("each student can reschedule up to 3 sessions a month.")

    previous_start = session["start"]
    session["start"] = new_start.isoformat()
    log_action("reschedule_session", {
        "session_id": session["session_id"],
        "student_id": student_id,
        "previous_start": previous_start,
        "new_start": session["start"],
        "caller_id": caller_id,
        "role": role
    })
    return {"session": session_view(session)}
