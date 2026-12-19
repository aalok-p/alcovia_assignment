from app.data import clean_id, dataset
from app.errors import forbidden, invalid_request, not_found

def can_student_self(caller_id, student_id):
    return clean_id(caller_id) == clean_id(student_id)

def can_parent_access(parent_id, student_id):
    parent = dataset()["parents"].get(clean_id(parent_id))
    if parent is None:
        return False
    return clean_id(student_id) in parent["student_ids"]

def can_coach_access(coach_id, student_id):
    coach = dataset()["coaches"].get(clean_id(coach_id))
    if coach is None:
        return False
    return clean_id(student_id) in coach["student_ids"]

def check_permission(caller_id, role, target_student_id=None):
    data = dataset()
    caller = clean_id(caller_id)
    target = clean_id(target_student_id) if target_student_id is not None else None

    if target is not None and not target:
        return invalid_request("student_id must be a non-empty string.")

    if target is not None and target not in data["students"]:
        return not_found(f"no student with id {target} exists.")

    if role == "teen":
        if caller not in data["students"]:
            return not_found(f"no student with id {caller} exists.")
        if target is None or can_student_self(caller, target):
            return None
        return forbidden(f"teens can act only on their own record. {caller} asked for {target}.")

    if role == "parent":
        if caller not in data["parents"]:
            return not_found(f"no parent with id {caller} exists.")
        if target is None or can_parent_access(caller, target):
            return None
        return forbidden(f"parents can act only on linked children. {caller} is not linked to {target}.")

    if role == "coach":
        if caller not in data["coaches"]:
            return not_found(f"no coach with id {caller} exists.")
        if target is None or can_coach_access(caller, target):
            return None
        return forbidden(f"coaches can act only on assigned students. {caller} is not assigned to {target}.")

    return not_found(f"role {role} is not one of teen, parent or coach.")
