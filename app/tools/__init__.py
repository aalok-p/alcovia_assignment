from app.tools import get_roadmap, list_students

MODULES = (list_students, get_roadmap)
TOOLS = {module.definition["name"]: module.run for module in MODULES}
TOOL_DEFINITIONS = [module.definition for module in MODULES]
