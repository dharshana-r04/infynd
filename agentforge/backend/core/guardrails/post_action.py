from backend.core.guardrails.pii_detector import redact_pii


def post_check(result: dict) -> dict:
    text = str(result)
    return {"validated": True, "result": redact_pii(text)}
