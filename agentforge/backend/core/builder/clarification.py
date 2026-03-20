import json
import re
from typing import Any

from langchain_community.llms import Ollama

from backend.config import OLLAMA_BASE_URL, OLLAMA_MODEL


def _extract_json(raw_text: str) -> dict[str, Any]:
    text = raw_text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("JSON not found in clarification response")
    return json.loads(text[start : end + 1])


def generate_clarification(intent: dict[str, Any], user_input: str = "") -> dict[str, Any]:
    if not bool(intent.get("needs_clarification", False)):
        return {"needs_clarification": False, "questions": []}

    llm = Ollama(base_url=OLLAMA_BASE_URL, model=OLLAMA_MODEL, temperature=0.2)
    prompt = f"""
You generate short clarifying questions for no-code automation requests.
Return ONLY JSON with this schema:
{{
  "needs_clarification": true,
  "questions": ["question 1", "question 2", "question 3"]
}}

Rules:
- Maximum 3 questions.
- Each question must be specific and answerable in one sentence.
- Ask only for missing details needed to build the workflow.

User request:
{user_input}

Parsed intent:
{json.dumps(intent, ensure_ascii=True)}
""".strip()

    try:
        raw = llm.invoke(prompt)
        parsed = _extract_json(raw)
        questions = [str(q).strip() for q in parsed.get("questions", []) if str(q).strip()]
    except Exception:
        questions = []

    return {
        "needs_clarification": len(questions) > 0,
        "questions": questions[:3],
    }
