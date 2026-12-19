from app.tools import list_students

MODULES = (list_students,)
TOOLS = {module.definition["name"]: module.run for module in MODULES}
TOOL_DEFINITIONS = [module.definition for module in MODULES]
