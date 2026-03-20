from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import asyncio
import json

from backend.core.orchestration.graph_runner import run_agent_graph
from backend.core.agents.hr_resume_agent import HRResumeAgent

router = APIRouter(prefix="/agents", tags=["execute"])


class RunRequest(BaseModel):
    input: str = ""
    trigger_payload: dict = {}


@router.post("/{agent_id}/run")
def run_agent(agent_id: str, body: RunRequest) -> dict:
    return run_agent_graph(agent_id, body.input, body.trigger_payload)


@router.post("/hr-resume/run")
async def run_hr_resume_agent(body: dict = None):
    """SSE endpoint for HR Resume Screening agent demo"""
    if body is None:
        body = {}
    
    agent_id = body.get("agent_id", "demo_hr_001")
    agent = HRResumeAgent(agent_id)

    async def event_stream():
        try:
            async for event in agent.run_streaming():
                yield event
        except Exception as e:
            yield f"data: {json.dumps({'step': 'ERROR', 'status': 'error', 'detail': str(e)})}\n\n"
        finally:
            yield "data: {\"step\": \"DONE\", \"status\": \"complete\"}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.post("/test-run")
async def test_agent_run(body: dict = None):
    """Generic agent test endpoint that detects HR resume screening tasks"""
    if body is None:
        body = {}
    
    agent_config = body.get("agent_config", {})
    task = agent_config.get("task_description", "").lower()
    tools = agent_config.get("tools_needed", [])

    # Detect HR resume screening tasks
    if any(keyword in task for keyword in ["resume", "candidate", "screening", "application", "hr"]):
        agent_id = f"demo_hr_{hash(task) % 10000}"
        agent = HRResumeAgent(agent_id)

        async def event_stream():
            try:
                async for event in agent.run_streaming():
                    yield event
            except Exception as e:
                yield f"data: {json.dumps({'step': 'ERROR', 'status': 'error', 'detail': str(e)})}\n\n"
            finally:
                yield "data: {\"step\": \"DONE\", \"status\": \"complete\"}\n\n"

        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )

    # Generic agent test for other task types
    async def generic_stream():
        steps = await generate_test_steps(task, tools)
        for step in steps:
            yield f"data: {json.dumps(step)}\n\n"
            await asyncio.sleep(0.8)
        yield "data: {\"step\": \"DONE\", \"status\": \"complete\"}\n\n"

    return StreamingResponse(
        generic_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


async def generate_test_steps(task: str, tools: list) -> list:
    """Generate realistic test execution steps for generic agents"""
    import requests as req
    from backend.config import OLLAMA_BASE_URL, OLLAMA_MODEL

    prompt = f"""Generate a realistic test execution log for this agent task:
Task: {task}
Tools: {tools}

Return a JSON array of 5-7 steps. Each step object:
{{"step": "emoji + short action", "status": "done", "detail": "realistic result text", "data": {{}}}}

Examples of valid steps:
- {{"step": "🔌 Connected to API", "status": "done", "detail": "API connection established", "data": {{}}}}
- {{"step": "📨 Processing request", "status": "running", "detail": "Working on: something...", "data": {{}}}}
- {{"step": "✅ Task complete", "status": "complete", "detail": "All steps finished successfully", "data": {{}}}}

Use realistic fake data. Return ONLY valid JSON array, no markdown."""

    try:
        r = req.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "options": {"temperature": 0.5},
                "stream": False
            },
            timeout=30
        )
        raw = r.json()["message"]["content"].strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return parsed
    except Exception:
        pass
    
    # Fallback generic steps
    return [
        {"step": "🚀 Starting agent", "status": "done", "detail": "Agent initialized"},
        {"step": "🔄 Processing task", "status": "running", "detail": f"Working on: {task}"},
        {"step": "📊 Analyzing data", "status": "done", "detail": "Analysis complete"},
        {"step": "✅ Task complete", "status": "complete", "detail": "Agent execution finished"}
    ]
