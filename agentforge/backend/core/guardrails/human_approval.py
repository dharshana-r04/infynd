from datetime import datetime


_QUEUE: list[dict] = []


def queue_approval(action: dict) -> dict:
    payload = {"action": action, "queued_at": datetime.utcnow().isoformat(), "status": "pending"}
    _QUEUE.append(payload)
    return payload


def list_pending() -> list[dict]:
    return _QUEUE
