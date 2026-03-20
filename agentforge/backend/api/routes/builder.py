import json
import re

from fastapi import APIRouter

from backend.core.agents.task_router import (
    detect_task_type,
    get_questions_for_task,
    get_workflow_nodes_for_task,
)


router = APIRouter(tags=["builder"])


@router.post("/builder/create-agent")
def create_agent(body: dict):
    task = str(body.get("prompt", "")).strip()
    task_type = detect_task_type(task)
    return {
        "intent": {"task_type": task_type.value},
        "questions": get_questions_for_task(task_type),
        "agent_config": {
            "name": body.get("name", "Custom Agent"),
            "task_type": task_type.value,
            "tools_needed": ["gmail"],
        },
        "workflow": {"nodes": get_workflow_nodes_for_task(task_type)},
    }


@router.post("/api/architect/clarify")
async def clarify(body: dict):
    task = str(body.get("task", "") or "").strip()
    task_type = str(body.get("task_type", "generic") or "generic")

    prompt = f"""
You are an AI agent builder assistant.
A user wants to build an agent for this task: "{task}"

Generate exactly 4 specific questions to ask the user
so you have all the information needed to build this agent.

Questions must be:
- Specific to THIS exact task (not generic)
- Ask for real values like email addresses,
  criteria, thresholds, channels, company name
- Short and clear, one sentence each
- Practical (things the agent actually needs)

Examples for "screen resumes":
- "What is your HR email inbox? (e.g. hr@company.com)"
- "What skills or experience are required?"

Examples for "daily planner notification":
- "What email should receive the daily plan?"
- "What time should the notification be sent?"
- "What calendar or task source should I pull from?"
- "What format: bullet list or paragraph summary?"

Examples for "sales followup":
- "Which email has your leads?"
- "How many days of silence before follow-up?"

Return ONLY a JSON array of 4 question strings.
No markdown, no explanation, just the array.
Example: ["Q1?", "Q2?", "Q3?", "Q4?"]
""".strip()

    try:
        import requests as req

        response = req.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.1",
                "prompt": prompt,
                "stream": False,
            },
            timeout=15,
        )
        raw = response.json().get("response", "").strip()
        raw = re.sub(r"```json|```", "", raw).strip()
        match = re.search(r"\[.*?\]", raw, re.DOTALL)
        if match:
            parsed = json.loads(match.group())
            if isinstance(parsed, list):
                questions = [str(q).strip() for q in parsed if str(q).strip()][:4]
                if len(questions) == 4:
                    return {
                        "questions": questions,
                        "task_type": task_type,
                    }
    except Exception as exc:
        print(f"Ollama clarify error: {exc}")

    detected = detect_task_type(task)
    return {
        "questions": get_questions_for_task(detected),
        "task_type": detected.value,
    }


@router.post("/api/architect/generate")
async def generate(body: dict):
    user_input = body.get("input", "")
    task_type = detect_task_type(user_input)
    nodes = get_workflow_nodes_for_task(task_type)

    agent_name = "Custom Agent"
    try:
        import requests as req

        r = req.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.1",
                "prompt": f"Give a short 3-word name for an AI agent that does: {user_input}. Reply with only the name, no explanation.",
                "stream": False,
            },
            timeout=10,
        )
        agent_name = r.json().get("response", "").strip() or agent_name
    except Exception:
        name_map = {
            "hr_resume_screening": "Resume Screening Agent",
            "sales_followup": "Sales Follow-up Agent",
            "slack_report": "Slack Report Agent",
            "invoice_chase": "Invoice Chase Agent",
            "social_media": "Social Media Agent",
            "support_tickets": "Support Ticket Agent",
        }
        agent_name = name_map.get(task_type.value, "Custom Automation Agent")

    return {
        "success": True,
        "agent_name": agent_name,
        "task_type": task_type.value,
        "tools_needed": ["gmail"],
        "trigger_type": "manual",
        "steps": nodes,
        "workflow_nodes": nodes,
        "confidence_score": 0.92,
        "needs_clarification": False,
    }
