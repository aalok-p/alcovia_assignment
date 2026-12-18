from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.errors import ToolError, invalid_request, not_found
from app.registry import handler_for, tool_list

ROLES = {"teen", "parent", "coach"}

app = FastAPI(title="Alcovia Tool Service", version="0.1.0")


@app.exception_handler(ToolError)
async def handle_tool_error(request, error):
    return JSONResponse(
        status_code=200,
        content={"ok": False, "error": {"code": error.code, "message": error.message}},
    )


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
    return {"tools": tool_list()}


@app.post("/tools/{tool_name}")
async def call_tool(tool_name: str, request: Request):
    try:
        payload = await request.json()
    except ValueError:
        raise invalid_request("Request body must be valid JSON.")

    caller_id, role, args = parse_payload(payload)
    handler = handler_for(tool_name)
    if handler is None:
        raise not_found(f"Unknown tool: {tool_name}")

    data = handler(caller_id, role, args)
    return {"ok": True, "data": data}
