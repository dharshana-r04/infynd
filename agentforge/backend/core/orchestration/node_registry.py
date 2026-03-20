from backend.core.rag.retriever import retrieve_context
from backend.core.memory.long_term import get_agent_memory
from backend.core.mcp.mcp_client import call_tool


def memory_load_node(state: dict) -> dict:
    state["memory"] = {"entries": get_agent_memory(state["agent_id"])[:20]}
    state["current_step"] = "memory_load"
    return state


def rag_retrieve_node(state: dict) -> dict:
    query = state["messages"][-1]["content"] if state["messages"] else ""
    state["rag_context"] = retrieve_context(state["agent_id"], query)
    state["current_step"] = "rag_retrieve"
    return state


def llm_reason_node(state: dict) -> dict:
    state["current_step"] = "llm_reason"
    state["plan"] = "analyze, optionally call tools, then summarize"
    return state


def tool_execute_node(state: dict) -> dict:
    state["current_step"] = "tool_execute"
    tool_result = call_tool("echo", {"message": "simulated tool run"})
    state["tool_calls"].append(tool_result)
    return state


def output_format_node(state: dict) -> dict:
    state["current_step"] = "output_format"
    state["output"] = "Agent run completed successfully."
    return state
