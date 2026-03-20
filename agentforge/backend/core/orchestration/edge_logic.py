def next_step(state: dict) -> str:
    if state.get("requires_approval"):
        return "approval"
    if state.get("error"):
        return "error"
    return "continue"
