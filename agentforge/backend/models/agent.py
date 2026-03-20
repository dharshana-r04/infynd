from sqlalchemy import Boolean, Column, DateTime, String, Text
from sqlalchemy.sql import func

from backend.db.postgres import Base


class Agent(Base):
    __tablename__ = "agents"

    id = Column(String, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False, default="")
    status = Column(String(32), nullable=False, default="draft")
    trigger_type = Column(String(32), nullable=False, default="manual")
    trigger_config = Column(Text, nullable=False, default="{}")
    department_scope = Column(String(64), nullable=False, default="general")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
