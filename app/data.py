import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
IST = timezone(timedelta(hours=5, minutes=30))

def read_json(name):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))

def iso_date(value):
    value = value.strip()
    if "/" in value:
        day, month, year = value.split("/")
        return f"{year}-{month}-{day}"
    return value

def ist_timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.astimezone(IST).isoformat()

def clean_id(value):
    return value.strip().upper()

def norm_student(item):
    return {
        **item,
        "student_id": clean_id(item["student_id"]),
        "name": item["name"].strip(),
        "joined_on": iso_date(item["joined_on"])
    }

def norm_parent(item):
    return {
        **item,
        "parent_id": clean_id(item["parent_id"]),
        "name": item["name"].strip(),
        "student_ids": [clean_id(x) for x in item["student_ids"]]
    }

def norm_coach(item):
    return {
        **item,
        "coach_id": clean_id(item["coach_id"]),
        "name": item["name"].strip(),
        "student_ids": [clean_id(x) for x in item["student_ids"]]
    }

def norm_session(item):
    return {
        **item,
        "session_id": clean_id(item["session_id"]),
        "student_id": clean_id(item["student_id"]),
        "mentor_id": clean_id(item["mentor_id"]),
        "mentor_name": item["mentor_name"].strip(),
        "start": ist_timestamp(item["start"]),
        "internal_note": (item.get("internal_note") or "").strip(),
        "summary_for_family": (item.get("summary_for_family") or "").strip()
    }

def norm_faq(item):
    return {
        **item,
        "faq_id": clean_id(item["faq_id"]),
        "question": item["question"].strip(),
        "answer": item["answer"].strip(),
        "updated_at": iso_date(item["updated_at"])
    }

def norm_log(item):
    return {
        **item,
        "log_id": clean_id(item["log_id"]),
        "student_id": clean_id(item["student_id"]),
        "date": iso_date(item["date"]),
        "text": item["text"].strip()
    }

def norm_milestone(item):
    return {
        **item,
        "milestone_id": clean_id(item["milestone_id"]),
        "title": item["title"].strip(),
        "status": item["status"].strip(),
        "due_date": iso_date(item["due_date"])
    }

def norm_goal(item):
    return {
        **item,
        "goal_id": clean_id(item["goal_id"]),
        "title": item["title"].strip(),
        "milestones": [norm_milestone(m) for m in item["milestones"]]
    }

def norm_roadmap(item):
    return {
        **item,
        "student_id": clean_id(item["student_id"]),
        "updated_at": iso_date(item["updated_at"]),
        "goals": [norm_goal(g) for g in item["goals"]]
    }

def unique_by(items, key):
    seen = set()
    result = []
    for item in items:
        value = item[key]
        if value not in seen:
            seen.add(value)
            result.append(item)
    return result

def load_dataset():
    meta = read_json("meta.json")
    students = [norm_student(x) for x in read_json("students.json")]
    parents = [norm_parent(x) for x in read_json("parents.json")]
    coaches = [norm_coach(x) for x in read_json("coaches.json")]
    sessions = unique_by(
        [norm_session(x) for x in read_json("sessions.json")], "session_id"
    )
    faqs = [norm_faq(x) for x in read_json("faqs.json")]
    logs = [norm_log(x) for x in read_json("progress_logs.json")]
    roadmaps = [norm_roadmap(x) for x in read_json("roadmaps.json")]

    return {
        "now": datetime.fromisoformat(meta["now"]),
        "timezone": meta["timezone"],
        "students": {x["student_id"]: x for x in students},
        "parents": {x["parent_id"]: x for x in parents},
        "coaches": {x["coach_id"]: x for x in coaches},
        "sessions": sessions,
        "session_index": {x["session_id"]: x for x in sessions},
        "faqs": faqs,
        "progress_logs": logs,
        "roadmaps": {x["student_id"]: x for x in roadmaps}
    }

DATA = None

def dataset():
    global DATA
    if DATA is None:
        DATA = load_dataset()
    return DATA

def reload_dataset():
    global DATA
    DATA = load_dataset()
    return DATA
