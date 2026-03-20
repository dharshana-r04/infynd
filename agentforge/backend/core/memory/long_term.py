from __future__ import annotations

import os
import uuid
from datetime import datetime

from langchain_community.llms import Ollama
from sqlalchemy import Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from backend.config import OLLAMA_BASE_URL, OLLAMA_MODEL, SQLITE_PATH


os.makedirs("./data", exist_ok=True)

Base = declarative_base()
engine = create_engine(f"sqlite:///{SQLITE_PATH}", future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


class AgentMemory(Base):
    __tablename__ = "agent_memory"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(64), index=True, nullable=False)
    content = Column(Text, nullable=False)
    memory_type = Column(String(32), nullable=False, default="episodic")
    importance_score = Column(Float, nullable=False, default=0.5)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    run_id = Column(String(64), nullable=False)


def init_memory_tables() -> None:
    Base.metadata.create_all(bind=engine)


def save_memory(agent_id: str, content: str, run_id: str) -> None:
    with SessionLocal() as session:
        row = AgentMemory(
            agent_id=agent_id,
            content=content,
            memory_type="episodic",
            importance_score=0.5,
            run_id=run_id,
        )
        session.add(row)
        session.commit()


def load_memories(agent_id: str, top_k: int = 20) -> list[str]:
    with SessionLocal() as session:
        rows = (
            session.query(AgentMemory)
            .filter(AgentMemory.agent_id == agent_id)
            .order_by(AgentMemory.importance_score.desc(), AgentMemory.created_at.desc())
            .limit(top_k)
            .all()
        )
        return [row.content for row in rows]


def _summarize_memories(contents: list[str]) -> str:
    llm = Ollama(base_url=OLLAMA_BASE_URL, model=OLLAMA_MODEL, temperature=0)
    joined = "\n".join(f"- {line}" for line in contents)
    prompt = (
        "Summarize the following memory entries into a compact factual memory. "
        "Focus on stable facts and recurring patterns only.\n\n"
        f"{joined}"
    )
    return llm.invoke(prompt).strip()


def prune_memories(agent_id: str) -> None:
    with SessionLocal() as session:
        total = session.query(AgentMemory).filter(AgentMemory.agent_id == agent_id).count()
        if total <= 200:
            return

        oldest_rows = (
            session.query(AgentMemory)
            .filter(AgentMemory.agent_id == agent_id)
            .order_by(AgentMemory.created_at.asc())
            .limit(50)
            .all()
        )
        if not oldest_rows:
            return

        summary_text = _summarize_memories([row.content for row in oldest_rows])
        old_ids = [row.id for row in oldest_rows]

        session.query(AgentMemory).filter(AgentMemory.id.in_(old_ids)).delete(synchronize_session=False)
        session.add(
            AgentMemory(
                agent_id=agent_id,
                content=summary_text or "Summarized historical memories.",
                memory_type="semantic",
                importance_score=0.7,
                run_id=f"prune-{uuid.uuid4()}",
            )
        )
        session.commit()
