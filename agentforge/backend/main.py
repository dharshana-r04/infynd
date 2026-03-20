from __future__ import annotations

import asyncio
import json
import os
import re
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import chromadb
import uvicorn
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import APIRouter, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from backend.config import CHROMA_PATH, ensure_data_dirs, get_settings
from backend.core.agents.task_router import (
    detect_task_type,
    get_questions_for_task,
    get_workflow_nodes_for_task,
)
from backend.core.builder.clarification import generate_clarification
from backend.core.builder.intent_parser import parse_intent
from backend.core.memory.long_term import init_memory_tables
from backend.core.orchestration.graph_runner import run_agent_graph
from backend.core.rag.ingestion import ingest_file
from backend.db.mysql import Base, SessionLocal, engine, init_db
from backend.models.agent import Agent
from backend.models.execution_log import ExecutionLog
from backend.api.routes import builder, execute, hr_agent, mcp


settings = get_settings()
scheduler = BackgroundScheduler(timezone="UTC")


def _init_storage() -> None:
    ensure_data_dirs()
    init_db()
    init_memory_tables()
    chromadb.PersistentClient(path=CHROMA_PATH)


def _ensure_demo_job() -> None:
    if scheduler.get_job("agentforge_heartbeat") is None:
        scheduler.add_job(
            id="agentforge_heartbeat",
            func=lambda: None,
            trigger="interval",
            minutes=10,
            replace_existing=True,
        )


@asynccontextmanager
async def lifespan(_: FastAPI):
    _init_storage()
    if not scheduler.running:
        _ensure_demo_job()
        scheduler.start()
    try:
        yield
    finally:
        if scheduler.running:
            scheduler.shutdown(wait=False)


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:5176",
        "http://localhost:5177",
        "http://localhost:5178",
        "http://localhost:5179",
        "http://localhost:3000",
        "http://localhost:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

router = APIRouter()


def _db() -> Session:
    session = SessionLocal()
    try:
        return session
    except Exception:
        session.close()
        raise


def _serialize_agent(agent: Agent) -> dict[str, Any]:
    return {
        "id": agent.id,
        "name": agent.name,
        "description": agent.description,
        "status": agent.status,
        "trigger_type": agent.trigger_type,
        "trigger_config": json.loads(agent.trigger_config or "{}"),
        "department_scope": agent.department_scope,
        "created_at": agent.created_at.isoformat() if getattr(agent, "created_at", None) else None,
    }


@router.post("/builder/create-agent")
def create_agent_from_builder(payload: dict[str, Any]) -> dict[str, Any]:
    user_prompt = str(payload.get("prompt", "")).strip()
    if not user_prompt:
        raise HTTPException(status_code=400, detail="Prompt is required")

    parsed = parse_intent(user_prompt)
    clarification = generate_clarification(parsed, user_prompt)

    workflow_nodes = [
        {"id": "memory_load", "label": "Load memory", "type": "memory"},
        {"id": "knowledge_lookup", "label": "Look up notes", "type": "memory"},
        {"id": "plan_step", "label": "Think through task", "type": "llm"},
        {"id": "check_step", "label": "Check conditions", "type": "condition"},
        {"id": "do_action", "label": "Do the action", "type": "tool"},
    ]
    workflow_edges = [
        {"id": "e1", "source": "memory_load", "target": "knowledge_lookup"},
        {"id": "e2", "source": "knowledge_lookup", "target": "plan_step"},
        {"id": "e3", "source": "plan_step", "target": "check_step"},
        {"id": "e4", "source": "check_step", "target": "do_action"},
    ]

    agent_id = str(uuid.uuid4())
    session = _db()
    try:
        row = Agent(
            id=agent_id,
            name=payload.get("name") or f"Agent {agent_id[:8]}",
            description=user_prompt,
            status="draft",
            trigger_type=parsed.get("trigger_type", "manual"),
            trigger_config=json.dumps(parsed.get("trigger_config", {})),
            department_scope=parsed.get("department_hint", "general"),
            is_active=True,
        )
        session.add(row)
        session.commit()
    finally:
        session.close()

    return {
        "agent_id": agent_id,
        "intent": parsed,
        "clarification": clarification,
        "workflow": {"nodes": workflow_nodes, "edges": workflow_edges},
        "tools_needed": parsed.get("tools_needed", []),
        "trigger": parsed.get("trigger_type", "manual"),
    }


@router.post("/api/architect/generate")
@router.post("/builder/parse-intent")
@router.post("/architect/generate")
def parse_intent_blueprint(payload: dict[str, Any]) -> dict[str, Any]:
    user_input = str(payload.get("input", "") or payload.get("description", "") or payload.get("prompt", "")).strip()
    if not user_input:
        return {"error": "No input provided"}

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

    agent_id = str(uuid.uuid4())
    session = _db()
    try:
        row = Agent(
            id=agent_id,
            name=payload.get("name") or agent_name,
            description=user_input,
            status="draft",
            trigger_type="manual",
            trigger_config=json.dumps({}),
            department_scope=task_type.value,
            is_active=True,
        )
        session.add(row)
        session.commit()
    finally:
        session.close()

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
        "agent_id": agent_id,
    }


@router.post("/api/architect/clarify")
def clarify(payload: dict[str, Any]) -> dict[str, Any]:
    task = str(payload.get("task", "") or "").strip()
    task_type = str(payload.get("task_type", "generic") or "generic")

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


@router.get("/agents")
def list_agents() -> dict[str, Any]:
    session = _db()
    try:
        rows = session.query(Agent).order_by(Agent.created_at.desc()).all()
        items: list[dict[str, Any]] = []
        for row in rows:
            latest = None
            try:
                latest = (
                    session.query(ExecutionLog)
                    .filter(ExecutionLog.agent_id == row.id)
                    .order_by(ExecutionLog.created_at.desc())
                    .first()
                )
            except Exception:
                latest = None
            payload = _serialize_agent(row)
            payload["is_active"] = bool(row.is_active)
            payload["latest_run_status"] = latest.status if latest else None
            payload["latest_run_at"] = latest.created_at.isoformat() if latest and latest.created_at else None
            items.append(payload)
        return {"items": items}
    finally:
        session.close()


@router.post("/agents")
def create_agent(payload: dict[str, Any]) -> dict[str, Any]:
    agent_id = str(uuid.uuid4())
    session = _db()
    try:
        row = Agent(
            id=agent_id,
            name=str(payload.get("name", f"Agent {agent_id[:8]}")),
            description=str(payload.get("description", "")),
            status=str(payload.get("status", "active")),
            trigger_type=str(payload.get("trigger_type", "manual")),
            trigger_config=json.dumps(payload.get("trigger_config", {})),
            department_scope=str(payload.get("department_scope", "general")),
            is_active=True,
        )
        session.add(row)
        session.commit()
        return _serialize_agent(row)
    finally:
        session.close()


@router.post("/agents/{agent_id}/run")
def run_agent(agent_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    session = _db()
    try:
        agent = session.query(Agent).filter(Agent.id == agent_id).first()
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")
        if not agent.is_active or str(agent.status).lower() == "paused":
            raise HTTPException(status_code=400, detail="Agent is paused. Resume before running.")

        user_input = str(payload.get("input", "Run this task"))
        result = run_agent_graph(agent_id=agent_id, user_input=user_input, trigger_payload=payload.get("trigger_payload", {}))

        try:
            log = ExecutionLog(
                agent_id=agent_id,
                run_id=result["run_id"],
                status=result.get("status", "completed"),
                summary=result.get("output", "")[:5000],
                tool_calls_json=json.dumps(result.get("tool_results", [])),
            )
            session.add(log)
            session.commit()
        except Exception:
            session.rollback()
        return result
    finally:
        session.close()


@router.get("/agents/{agent_id}/runs/latest")
def latest_run(agent_id: str) -> dict[str, Any]:
    session = _db()
    try:
        agent = session.query(Agent).filter(Agent.id == agent_id).first()
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")

        try:
            latest = (
                session.query(ExecutionLog)
                .filter(ExecutionLog.agent_id == agent_id)
                .order_by(ExecutionLog.created_at.desc())
                .first()
            )
        except Exception:
            latest = None
        if latest is None:
            return {"agent_id": agent_id, "latest": None}

        return {
            "agent_id": agent_id,
            "latest": {
                "run_id": latest.run_id,
                "status": latest.status,
                "summary": latest.summary,
                "created_at": latest.created_at.isoformat() if latest.created_at else None,
            },
        }
    finally:
        session.close()


@router.post("/agents/{agent_id}/pause")
def pause_agent(agent_id: str) -> dict[str, Any]:
    session = _db()
    try:
        agent = session.query(Agent).filter(Agent.id == agent_id).first()
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")

        agent.status = "paused"
        agent.is_active = False
        session.add(agent)
        session.commit()
        return {"agent_id": agent_id, "status": "paused", "is_active": False}
    finally:
        session.close()


@router.post("/agents/{agent_id}/resume")
def resume_agent(agent_id: str) -> dict[str, Any]:
    session = _db()
    try:
        agent = session.query(Agent).filter(Agent.id == agent_id).first()
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")

        agent.status = "active"
        agent.is_active = True
        session.add(agent)
        session.commit()
        return {"agent_id": agent_id, "status": "active", "is_active": True}
    finally:
        session.close()


@router.delete("/agents/{agent_id}")
def delete_agent(agent_id: str) -> dict[str, Any]:
    session = _db()
    try:
        agent = session.query(Agent).filter(Agent.id == agent_id).first()
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")

        try:
            session.query(ExecutionLog).filter(ExecutionLog.agent_id == agent_id).delete()
        except Exception:
            pass
        session.delete(agent)
        session.commit()
        return {"deleted": True, "agent_id": agent_id}
    finally:
        session.close()


@router.get("/agents/{agent_id}/run/stream")
async def run_agent_stream(agent_id: str, input: str = "Run this task") -> StreamingResponse:
    session = _db()
    try:
        agent = session.query(Agent).filter(Agent.id == agent_id).first()
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")
    finally:
        session.close()

    result = run_agent_graph(agent_id=agent_id, user_input=input, trigger_payload={})
    output = result.get("output", "")

    async def event_stream():
        for token in output.split():
            yield f"data: {token}\\n\\n"
            await asyncio.sleep(0.03)
        yield "data: [DONE]\\n\\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/agents/{agent_id}/knowledge")
async def upload_knowledge(agent_id: str, file: UploadFile = File(...), notes: str = Form(default="")) -> dict[str, Any]:
    uploads_dir = Path("./data/uploads")
    uploads_dir.mkdir(parents=True, exist_ok=True)
    target_path = uploads_dir / f"{agent_id}_{file.filename}"

    content = await file.read()
    target_path.write_bytes(content)
    chunk_count = ingest_file(agent_id=agent_id, file_path=str(target_path))

    return {
        "agent_id": agent_id,
        "file_name": file.filename,
        "notes": notes,
        "chunks_indexed": chunk_count,
    }


@router.get("/demo")
def demo() -> dict[str, Any]:
    return {
        "title": "AgentForge local demo",
        "steps": [
            "Create an agent in plain English.",
            "Answer up to three focused follow-up questions.",
            "Preview the workflow and deploy.",
            "Run a test and watch live progress.",
        ],
        "local_stack": {
            "llm": "Ollama llama3.1",
            "embeddings": "Ollama nomic-embed-text",
            "database": "SQLite",
            "vector_store": "Local ChromaDB",
        },
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "ollama": "http://localhost:11434", "model": "llama3.1"}


app.include_router(router)
app.include_router(router, prefix=settings.api_prefix)
app.include_router(builder.router)
app.include_router(builder.router, prefix=settings.api_prefix)
app.include_router(execute.router, prefix="/api")
app.include_router(execute.router, prefix=settings.api_prefix)
app.include_router(hr_agent.router, prefix="/api")
app.include_router(hr_agent.router, prefix=settings.api_prefix)
app.include_router(mcp.router, prefix="/api")
app.include_router(mcp.router, prefix=settings.api_prefix)


if __name__ == "__main__":
    os.makedirs("./data", exist_ok=True)
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
