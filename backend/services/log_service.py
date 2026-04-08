"""
services/log_service.py
-----------------------
Business logic for writing and reading audit log entries.
"""

import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy.orm import Session

from models.log import AuditLog


def write_log(
    db: Session,
    agent_id: str,
    action: str,
    resource: str,
    decision: str,
    confidence_score: float,
    metadata: Optional[dict[str, Any]] = None,
) -> AuditLog:
    """Persist an immutable audit log entry for every access decision."""
    entry = AuditLog(
        id=str(uuid.uuid4()),
        agent_id=agent_id,
        action=action,
        resource=resource,
        timestamp=datetime.now(timezone.utc),
        decision=decision,
        confidence_score=confidence_score,
        extra_metadata=metadata or {},
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def get_logs_for_agent(
    db: Session,
    agent_id: str,
    limit: int = 100,
) -> list[AuditLog]:
    """Retrieve the most recent audit logs for a given agent."""
    return (
        db.query(AuditLog)
        .filter(AuditLog.agent_id == agent_id)
        .order_by(AuditLog.timestamp.desc())
        .limit(limit)
        .all()
    )


def get_all_logs(db: Session, limit: int = 200) -> list[AuditLog]:
    """Retrieve the most recent audit logs across all agents."""
    return (
        db.query(AuditLog)
        .order_by(AuditLog.timestamp.desc())
        .limit(limit)
        .all()
    )
