import uuid
from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter(prefix="/agents", tags=["agents"])
_AGENTS: dict[str, dict] = {}


class AgentCreate(BaseModel):
    name: str
    description: str = ""
    trigger_type: str = "manual"
    trigger_config: dict = {}
    tools: list[str] = []


@router.get("")
def list_agents() -> list[dict]:
    return list(_AGENTS.values())


@router.post("")
def create_agent(body: AgentCreate) -> dict:
    agent_id = str(uuid.uuid4())
    record = {
        "id": agent_id,
        "name": body.name,
        "description": body.description,
        "trigger_type": body.trigger_type,
        "trigger_config": body.trigger_config,
        "tools": body.tools,
        "status": "active",
    }
    _AGENTS[agent_id] = record
    return record


@router.delete("/{agent_id}")
def delete_agent(agent_id: str) -> dict:
    existed = _AGENTS.pop(agent_id, None)
    return {"deleted": bool(existed), "agent_id": agent_id}
