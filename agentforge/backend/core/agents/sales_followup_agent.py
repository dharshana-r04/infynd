from typing import Any


def run_sales_agent(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "status": "completed",
        "task_type": "sales_followup",
        "message": "Sales follow-up flow completed",
        "payload": payload,
    }
