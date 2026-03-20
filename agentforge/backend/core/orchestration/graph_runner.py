from __future__ import annotations

import json
import os
import re
import uuid
from typing import Any, TypedDict

from langchain_community.llms import Ollama
try:
    from langgraph.checkpoint.sqlite import SqliteSaver
except ImportError:
    SqliteSaver = None
    from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from backend.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from backend.core.mcp.tool_registry import discover_tools
from backend.core.memory.long_term import load_memories, prune_memories, save_memory
from backend.core.rag.embedder import embed_text
from backend.core.rag.vector_store import query


os.makedirs("./data", exist_ok=True)
CHECKPOINT_PATH = "./data/langgraph_checkpoints.db"


class AgentState(TypedDict, total=False):
    agent_id: str
    run_id: str
    messages: list[dict[str, str]]
    memory: list[str]
    rag_context: list[str]
    tool_results: list[dict[str, Any]]
    current_step: str
    output: str
    requires_approval: bool
    error: str | None
    needs_clarification: bool
    needs_approval: bool
    ready_to_act: bool
    prompt_context: str


def _extract_json(raw_text: str) -> dict[str, Any]:
    text = raw_text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("Missing JSON object")
    return json.loads(text[start : end + 1])


def memory_load_node(state: AgentState) -> AgentState:
    return {
        "memory": load_memories(state["agent_id"], top_k=20),
        "current_step": "memory_load_node",
    }


def rag_retrieve_node(state: AgentState) -> AgentState:
    user_text = state.get("messages", [{"content": ""}])[-1].get("content", "")
    if not user_text.strip():
        return {"rag_context": [], "current_step": "rag_retrieve_node"}

    query_embedding = embed_text(user_text)
    rag_context = query(state["agent_id"], query_embedding, n_results=5)
    return {
        "rag_context": rag_context,
        "current_step": "rag_retrieve_node",
    }


def context_build_node(state: AgentState) -> AgentState:
    memory_block = "\n".join(state.get("memory", [])) or "No memory yet."
    rag_block = "\n".join(state.get("rag_context", [])) or "No reference knowledge found."
    user_text = state.get("messages", [{"content": ""}])[-1].get("content", "")
    context = (
        "You are running an automation agent.\n"
        "Use memory and reference notes to produce a practical next action.\n\n"
        f"Memory:\n{memory_block}\n\n"
        f"Reference notes:\n{rag_block}\n\n"
        f"Latest request:\n{user_text}\n"
    )
    return {"prompt_context": context, "current_step": "context_build_node"}


def llm_reason_node(state: AgentState) -> AgentState:
    llm = Ollama(base_url=OLLAMA_BASE_URL, model=OLLAMA_MODEL, temperature=0.2)
    reasoning_prompt = (
        state.get("prompt_context", "")
        + "\nReturn ONLY JSON with keys: "
        + "needs_clarification (bool), needs_approval (bool), ready_to_act (bool), "
        + "proposed_tools (array of tool names), response (string)."
    )

    try:
        parsed = _extract_json(llm.invoke(reasoning_prompt))
    except Exception as exc:
        parsed = {
            "needs_clarification": False,
            "needs_approval": False,
            "ready_to_act": False,
            "proposed_tools": [],
            "response": f"I could not fully reason this run: {exc}",
        }

    return {
        "needs_clarification": bool(parsed.get("needs_clarification", False)),
        "needs_approval": bool(parsed.get("needs_approval", False)),
        "ready_to_act": bool(parsed.get("ready_to_act", False)),
        "requires_approval": bool(parsed.get("needs_approval", False)),
        "output": str(parsed.get("response", "")),
        "tool_results": [{"requested_tools": parsed.get("proposed_tools", [])}],
        "current_step": "llm_reason_node",
    }


def tool_execute_node(state: AgentState) -> AgentState:
    available_tools = set(discover_tools())
    requested = []
    if state.get("tool_results"):
        requested = state["tool_results"][0].get("requested_tools", [])

    executed: list[dict[str, Any]] = []
    for tool_name in requested:
        if tool_name in available_tools:
            executed.append({"tool": tool_name, "result": "executed (safe mock)"})
        else:
            executed.append({"tool": tool_name, "result": "skipped (not registered)"})

    return {"tool_results": executed, "current_step": "tool_execute_node"}


def output_format_node(state: AgentState) -> AgentState:
    base = state.get("output", "")
    tool_lines = []
    for item in state.get("tool_results", []):
        tool_lines.append(f"- {item.get('tool', 'tool')}: {item.get('result', '')}")

    tool_block = "\n".join(tool_lines) if tool_lines else "- No tools were used this run."
    final_output = f"{base}\n\nActions taken:\n{tool_block}".strip()
    return {"output": final_output, "current_step": "output_format_node"}


def memory_save_node(state: AgentState) -> AgentState:
    save_memory(state["agent_id"], state.get("output", ""), state["run_id"])
    prune_memories(state["agent_id"])
    return {"current_step": "memory_save_node"}


def _reasoning_branch(state: AgentState) -> str:
    if state.get("needs_clarification", False):
        return "needs_clarification"
    if state.get("needs_approval", False):
        return "needs_approval"
    return "ready_to_act"


def _build_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("memory_load_node", memory_load_node)
    workflow.add_node("rag_retrieve_node", rag_retrieve_node)
    workflow.add_node("context_build_node", context_build_node)
    workflow.add_node("llm_reason_node", llm_reason_node)
    workflow.add_node("tool_execute_node", tool_execute_node)
    workflow.add_node("output_format_node", output_format_node)
    workflow.add_node("memory_save_node", memory_save_node)

    workflow.add_edge(START, "memory_load_node")
    workflow.add_edge("memory_load_node", "rag_retrieve_node")
    workflow.add_edge("rag_retrieve_node", "context_build_node")
    workflow.add_edge("context_build_node", "llm_reason_node")

    workflow.add_conditional_edges(
        "llm_reason_node",
        _reasoning_branch,
        {
            "needs_clarification": "output_format_node",
            "needs_approval": "output_format_node",
            "ready_to_act": "tool_execute_node",
        },
    )

    workflow.add_edge("tool_execute_node", "output_format_node")
    workflow.add_edge("output_format_node", "memory_save_node")
    workflow.add_edge("memory_save_node", END)

    if SqliteSaver is not None:
        checkpointer = SqliteSaver.from_conn_string(CHECKPOINT_PATH)
    else:
        checkpointer = InMemorySaver()
    return workflow.compile(checkpointer=checkpointer)


_GRAPH = _build_graph()


def run_agent_graph(agent_id: str, user_input: str, trigger_payload: dict | None = None) -> dict[str, Any]:
    run_id = str(uuid.uuid4())
    initial_state: AgentState = {
        "agent_id": agent_id,
        "run_id": run_id,
        "messages": [{"role": "user", "content": user_input}],
        "memory": [],
        "rag_context": [],
        "tool_results": [],
        "current_step": "start",
        "output": "",
        "requires_approval": False,
        "error": None,
        "needs_clarification": False,
        "needs_approval": False,
        "ready_to_act": False,
        "prompt_context": "",
    }

    result = _GRAPH.invoke(
        initial_state,
        config={
            "configurable": {
                "thread_id": run_id,
                "trigger_payload": trigger_payload or {},
            }
        },
    )

    return {
        "agent_id": agent_id,
        "run_id": run_id,
        "status": "completed" if not result.get("error") else "failed",
        "output": result.get("output", ""),
        "tool_results": result.get("tool_results", []),
        "requires_approval": result.get("requires_approval", False),
        "error": result.get("error"),
    }
