def generate_agent_config(intent: dict, answers: dict[str, str]) -> dict:
    name = "Custom Agent"
    if "invoice" in intent.get("raw_prompt", "").lower():
        name = "Invoice Automation Agent"

    nodes = [
        "memory_load",
        "rag_retrieve",
        "context_build",
        "llm_reason",
        "tool_execute",
        "output_format",
        "memory_save",
    ]
    edges = [
        ["memory_load", "rag_retrieve"],
        ["rag_retrieve", "context_build"],
        ["context_build", "llm_reason"],
        ["llm_reason", "tool_execute"],
        ["tool_execute", "output_format"],
        ["output_format", "memory_save"],
    ]
    return {
        "name": name,
        "description": intent.get("raw_prompt", ""),
        "nodes": nodes,
        "edges": edges,
        "tools": intent.get("tools_needed", []),
        "trigger": intent.get("trigger", "manual"),
        "trigger_config": answers,
        "memory_config": {"enabled": True, "max_entries": 200},
        "rag_config": {"enabled": True, "top_k": 5},
    }
