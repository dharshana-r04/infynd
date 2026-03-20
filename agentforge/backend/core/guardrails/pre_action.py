from backend.core.guardrails.scope_enforcer import enforce_scope


HIGH_RISK_ACTIONS = {
    "send_email_to_external",
    "bulk_send",
    "delete_record",
    "make_payment",
    "post_publicly",
}


def pre_check(tool_name: str, params: dict, agent_context: dict) -> dict:
    scope_ok = enforce_scope(agent_context.get("department_scope", "general"), tool_name)
    requires_approval = params.get("action_type") in HIGH_RISK_ACTIONS
    return {
        "allowed": scope_ok,
        "requires_approval": requires_approval,
        "reason": "scope_blocked" if not scope_ok else "ok",
    }
