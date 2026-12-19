from datetime import date

from app.data import clean_id, dataset, iso_date
from app.errors import invalid_request

definition = {
    "name": "get_progress",
    "description": (
        "List a student's progress log entries between two dates, earliest first. "
        "from and to are inclusive and optional; omit either to leave that side open. "
        "Returns an empty entries list when no logs fall in the range."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "student_id": {
                "type": "string",
                "description": "Student id, for example ST012."
            },
            "from": {
                "type": "string",
                "description": "Optional start date, yyyy-mm-dd, inclusive."
            },
            "to": {
                "type": "string",
                "description": "Optional end date, yyyy-mm-dd, inclusive."
            }
        },
        "required": ["student_id"]
    }
}

def parse_date(value, field):
    if not isinstance(value, str) or not value.strip():
        raise invalid_request(f"{field} must be a date in yyyy-mm-dd format.")
    try:
        return date.fromisoformat(iso_date(value.strip()))
    except ValueError:
        raise invalid_request(f"{field} must be a date in yyyy-mm-dd format.")

def run(caller_id, role, args):
    student_id = args.get("student_id")
    if not isinstance(student_id, str) or not student_id.strip():
        raise invalid_request("student_id must be a non-empty string.")
    start = parse_date(args["from"], "from") if args.get("from") is not None else None
    end = parse_date(args["to"], "to") if args.get("to") is not None else None
    if start and end and start > end:
        raise invalid_request("from must not be after to.")

    student_id = clean_id(student_id)
    entries = []
    for log in dataset()["progress_logs"]:
        if log["student_id"] != student_id:
            continue
        logged = date.fromisoformat(log["date"])
        if start and logged < start:
            continue
        if end and logged > end:
            continue
        entries.append({
            "log_id": log["log_id"],
            "student_id": log["student_id"],
            "date": log["date"],
            "text": log["text"]
        })

    entries.sort(key=lambda e: e["date"])
    return {"entries": entries}
