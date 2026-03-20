def handle_webhook(agent_id: str, payload: dict) -> dict:
    return {"agent_id": agent_id, "accepted": True, "payload": payload}
