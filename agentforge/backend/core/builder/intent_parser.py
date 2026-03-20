import json
import re
from typing import Any

from langchain_community.llms import Ollama

from backend.config import OLLAMA_BASE_URL, OLLAMA_MODEL


SYSTEM_PROMPT = """
You are an intent parser for a no-code automation platform.
Return ONLY a valid JSON object with exactly these fields:
{
  "task_type": "string",
  "tools_needed": ["string"],
  "trigger_type": "manual|schedule|event",
  "trigger_config": {"any": "json"},
  "conditions": ["string"],
  "department_hint": "string",
  "confidence_score": 0.0
}

Rules:
- Output must be strict JSON, no markdown.
- Keep tools_needed concise (e.g., gmail, slack, jira, sheets, notion, hubspot).
- If information is missing, still infer best effort and lower confidence_score.
""".strip()


def _extract_json(raw_text: str) -> dict[str, Any]:
    text = raw_text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in model output")
    return json.loads(text[start : end + 1])


def parse_intent(user_input: str) -> dict[str, Any]:
    llm = Ollama(base_url=OLLAMA_BASE_URL, model=OLLAMA_MODEL, temperature=0)
    prompt = f"{SYSTEM_PROMPT}\n\nUser request:\n{user_input}"

    try:
        raw = llm.invoke(prompt)
        parsed = _extract_json(raw)
    except Exception:
        parsed = {
            "task_type": "general_automation",
            "tools_needed": [],
            "trigger_type": "manual",
            "trigger_config": {},
            "conditions": [],
            "department_hint": "general",
            "confidence_score": 0.4,
        }

    confidence = float(parsed.get("confidence_score", 0.0) or 0.0)
    confidence = max(0.0, min(1.0, confidence))

    return {
        "task_type": str(parsed.get("task_type", "general_automation")),
        "tools_needed": [str(t) for t in parsed.get("tools_needed", [])],
        "trigger_type": str(parsed.get("trigger_type", "manual")),
        "trigger_config": parsed.get("trigger_config", {}) or {},
        "conditions": [str(c) for c in parsed.get("conditions", [])],
        "department_hint": str(parsed.get("department_hint", "general")),
        "confidence_score": confidence,
        "needs_clarification": confidence < 0.75,
    }
