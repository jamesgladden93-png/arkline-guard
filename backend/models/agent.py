"""
models/agent.py
---------------
ORM model for registered AI agents.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, DateTime, JSON
from database.db import Base


class Agent(Base):
    __tablename__ = "agents"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    owner_id = Column(String, nullable=False)
    platform = Column(String, nullable=False)          # e.g. flowise, n8n, custom
    permissions = Column(JSON, nullable=False, default=list)  # list of allowed action strings
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
