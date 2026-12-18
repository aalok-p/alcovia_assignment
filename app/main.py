from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError

from app.errors import (
    ToolError,
    error_response,
    invalid_request,
    not_found,
    ok_response,
)

ROLES = {"teen", "parent", "coach"}
TOOLS = {}
TOOL_DEFINITIONS = {}

app = FastAPI(title="Alcovia Tool Service", version="0.1.0")

@app.exception_handler(ToolError)
async def handle_tool_error(request, error):
    return error_response(error)

@app.exception_handler(RequestValidationError)
async def handle_validation_error(request, error):
    message = "Request body must match the expected format."
    return error_response(invalid_request(message))

def parse_payload(payload):
    if not isinstance(payload, dict):
        raise invalid_request("Request body must be a JSON object.")
    caller_id = payload.get("caller_id")
    role = payload.get("role")
    args = payload.get("args", {})
    if not isinstance(caller_id, str) or not caller_id.strip():
        raise invalid_request("caller_id must be a non-empty string.")
    if role not in ROLES:
        raise invalid_request("role must be one of: teen, parent, coach.")
    if not isinstance(args, dict):
        raise invalid_request("args must be a JSON object.")
    return caller_id, role, args

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/tools")
def list_tools():
    return {"tools": list(TOOL_DEFINITIONS.values())}

@app.post("/tools/{tool_name}")
async def call_tool(tool_name: str, request: Request):
    handler = TOOLS.get(tool_name)
    if handler is None:
        raise not_found(f"Unknown tool: {tool_name}")
    try:
        payload = await request.json()
    except ValueError:
        raise invalid_request("Request body must be valid JSON.")
    caller_id, role, args = parse_payload(payload)
    data = handler(caller_id, role, args)
    return ok_response(data)
