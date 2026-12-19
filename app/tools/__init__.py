from app.tools import (
    escalate_to_coach,
    get_progress,
    get_roadmap,
    list_sessions,
    list_students,
    log_feedback,
    reschedule_session,
    search_faqs,
)

MODULES = (
    list_students,
    get_roadmap,
    list_sessions,
    get_progress,
    search_faqs,
    reschedule_session,
    escalate_to_coach,
    log_feedback,
)
TOOLS = {module.definition["name"]: module for module in MODULES}
TOOL_DEFINITIONS = [module.definition for module in MODULES]
