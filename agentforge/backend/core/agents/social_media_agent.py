from typing import Any


def run_social_agent(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "status": "completed",
        "task_type": "social_media",
        "message": "Social media flow completed",
        "payload": payload,
    }
