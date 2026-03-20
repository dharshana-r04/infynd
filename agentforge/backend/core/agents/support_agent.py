from typing import Any


def run_support_agent(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "status": "completed",
        "task_type": "support_tickets",
        "message": "Support ticket flow completed",
        "payload": payload,
    }
