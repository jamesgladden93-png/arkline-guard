"""
routes/logs.py
--------------
Read-only endpoints for querying the audit log.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database.db import get_db
from services import log_service
from utils.schemas import AuditLogResponse

router = APIRouter(prefix="/logs", tags=["Audit Logs"])


@router.get("/", response_model=list[AuditLogResponse])
def get_all_logs(
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Retrieve the most recent audit log entries across all agents."""
    return log_service.get_all_logs(db=db, limit=limit)


@router.get("/agent/{agent_id}", response_model=list[AuditLogResponse])
def get_logs_for_agent(
    agent_id: str,
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Retrieve audit log entries for a specific agent."""
    return log_service.get_logs_for_agent(db=db, agent_id=agent_id, limit=limit)
