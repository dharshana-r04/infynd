from typing import Any


def run_invoice_agent(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "status": "completed",
        "task_type": "invoice_chase",
        "message": "Invoice chase flow completed",
        "payload": payload,
    }
