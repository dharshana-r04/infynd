from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.sql import func

from backend.db.postgres import Base


class MemoryEntry(Base):
    __tablename__ = "agent_memory"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String, index=True, nullable=False)
    memory_type = Column(String(32), nullable=False, default="episodic")
    content = Column(Text, nullable=False)
    importance_score = Column(Float, nullable=False, default=0.5)
    run_id = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_accessed = Column(DateTime(timezone=True), server_default=func.now())
