from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.memory.long_term import get_agent_memory, add_agent_memory


router = APIRouter(prefix="/agents", tags=["memory"])


class MemoryCreate(BaseModel):
    content: str
    memory_type: str = "episodic"
    importance_score: float = 0.5


@router.get("/{agent_id}/memory")
def list_memory(agent_id: str) -> list[dict]:
    return get_agent_memory(agent_id)


@router.post("/{agent_id}/memory")
def create_memory(agent_id: str, body: MemoryCreate) -> dict:
    return add_agent_memory(agent_id, body.model_dump())
