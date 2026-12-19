import json
import os
from datetime import datetime
from pathlib import Path

from app.data import IST, dataset

DEFAULT_LOG_PATH = Path(__file__).resolve().parent.parent / "actions_log.jsonl"

def log_path():
    override = os.environ.get("ALCOVIA_ACTIONS_LOG")
    return Path(override) if override else DEFAULT_LOG_PATH

def log_action(action, details):
    entry = {
        "action": action,
        "details": details,
        "timestamp": dataset()["now"].isoformat()
    }
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry) + "\n")
    return entry

def read_actions():
    path = log_path()
    if not path.exists():
        return []
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            entries.append(json.loads(line))
    return entries

def clear_actions():
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("", encoding="utf-8")

def next_action_id(action, prefix):
    count = sum(1 for entry in read_actions() if entry["action"] == action)
    return f"{prefix}-{count + 1:04d}"

def reschedules_in_month(student_id, year, month):
    count = 0
    for entry in read_actions():
        if entry["action"] != "reschedule_session":
            continue
        if entry["details"].get("student_id") != student_id:
            continue
        when = datetime.fromisoformat(entry["timestamp"]).astimezone(IST)
        if when.year == year and when.month == month:
            count += 1
    return count
