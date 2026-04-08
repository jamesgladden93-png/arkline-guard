"""
models/log.py
-------------
ORM model for immutable audit log entries.
Every /check-access call produces exactly one log row.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Float, DateTime, JSON
from database.db import Base


class AuditLog(Base):
    __tablename__ = "logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String, nullable=False)
    action = Column(String, nullable=False)
    resource = Column(String, nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    decision = Column(String, nullable=False)          # allow | deny | require_approval
    confidence_score = Column(Float, nullable=False)
    extra_metadata = Column("metadata", JSON, nullable=True, default=dict)
