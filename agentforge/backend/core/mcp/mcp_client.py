def call_tool(tool_name: str, params: dict) -> dict:
    return {"tool": tool_name, "params": params, "result": "ok"}
