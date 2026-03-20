from typing import Any


def init_state(agent_id: str, run_id: str, user_input: str, trigger_payload: dict[str, Any]) -> dict:
    return {
        "agent_id": agent_id,
        "run_id": run_id,
        "messages": [{"role": "user", "content": user_input}],
        "memory": {},
        "rag_context": [],
        "tool_calls": [],
        "current_step": "start",
        "output": "",
        "requires_approval": False,
        "error": None,
        "trigger_payload": trigger_payload,
    }
