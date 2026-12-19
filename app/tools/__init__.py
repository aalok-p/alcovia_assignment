from app.tools import (
    get_progress,
    get_roadmap,
    list_sessions,
    list_students,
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
)
TOOLS = {module.definition["name"]: module for module in MODULES}
TOOL_DEFINITIONS = [module.definition for module in MODULES]
