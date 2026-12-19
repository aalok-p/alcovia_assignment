from fastapi import FastAPI, Request

from app.actions import clear_actions
from app.authz import check_permission
from app.data import reload_dataset
from app.errors import (ToolError, error_response, invalid_request, not_found, ok_response)
from app.tools import TOOL_DEFINITIONS, TOOLS

app = FastAPI(title="Alcovia t1", version="0.1.0")

@app.exception_handler(ToolError)
async def handle_tool_error(request, error):
    return error_response(error)

@app.exception_handler(Exception)
async def handle_unexpected_error(request, error):
    return error_response(invalid_request("the request could not be processed."))

def target_student(args):
    student_id = args.get("student_id")
    if student_id is not None and not isinstance(student_id, str):
        raise invalid_request("student_id must be a string.")
    return student_id

def parse_payload(payload):
    if not isinstance(payload, dict):
        raise invalid_request("Request body must be a JSON object.")
    caller_id = payload.get("caller_id")
    role = payload.get("role")
    args = payload.get("args", {})
    if not isinstance(caller_id, str) or not caller_id.strip():
        raise invalid_request("caller_id must be a non-empty string.")
    if role not in ("teen", "parent", "coach"):
        raise invalid_request("role must be one of: teen, parent, coach.")
    if not isinstance(args, dict):
        raise invalid_request("args must be a JSON object.")
    return caller_id, role, args

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/tools")
def list_tools():
    return {"tools": TOOL_DEFINITIONS}

@app.post("/reset")
def reset():
    reload_dataset()
    clear_actions()
    return ok_response({"status": "reset"})

@app.post("/tools/{tool_name}")
async def call_tool(tool_name: str, request: Request):
    tool = TOOLS.get(tool_name)
    if tool is None:
        raise not_found(f"Unknown tool: {tool_name}")
    try:
        payload = await request.json()
    except ValueError:
        raise invalid_request("Request body must be valid JSON.")
    caller_id, role, args = parse_payload(payload)
    target = tool.scope(args) if hasattr(tool, "scope") else target_student(args)
    denied = check_permission(caller_id, role, target)
    if denied is not None:
        raise denied
    data = tool.run(caller_id, role, args)
    return ok_response(data)
