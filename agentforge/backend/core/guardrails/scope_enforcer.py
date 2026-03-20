SCOPE_RULES = {
    "sales": {"gmail", "slack", "hubspot", "sheets"},
    "finance": {"gmail", "slack", "sheets"},
    "hr": {"gmail", "notion"},
    "general": {"gmail", "slack", "sheets", "notion", "jira", "hubspot"},
}


def enforce_scope(department_scope: str, tool_name: str) -> bool:
    tool_family = tool_name.split("_")[0]
    allowed = SCOPE_RULES.get(department_scope, set())
    return tool_family in allowed
