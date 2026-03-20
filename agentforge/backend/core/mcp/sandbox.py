def run_sandboxed(tool_name: str, params: dict) -> dict:
    # A production implementation should isolate tool execution.
    return {"tool": tool_name, "safe": True, "params": params}
