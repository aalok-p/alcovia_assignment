from fastapi.responses import JSONResponse

class ToolError(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message

def invalid_request(message):
    return ToolError("invalid_request", message)

def forbidden(message):
    return ToolError("forbidden", message)

def not_found(message):
    return ToolError("not_found", message)

def needs_clarification(message):
    return ToolError("needs_clarification", message)

def ok_response(data):
    return {"ok": True, "data": data}

def error_response(error):
    return JSONResponse(
        status_code=200,
        content={"ok": False, "error": {"code": error.code, "message": error.message}},
    )
