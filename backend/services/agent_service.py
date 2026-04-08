"""
services/agent_service.py
-------------------------
Business logic for agent registration and retrieval.
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from models.agent import Agent


def create_agent(
    db: Session,
    name: str,
    owner_id: str,
    platform: str,
    permissions: list[str],
) -> Agent:
    """Register a new AI agent and persist it to the database."""
    agent = Agent(
        id=str(uuid.uuid4()),
        name=name,
        owner_id=owner_id,
        platform=platform,
        permissions=permissions,
        created_at=datetime.now(timezone.utc),
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


def get_agent(db: Session, agent_id: str) -> Optional[Agent]:
    """Retrieve a single agent by its UUID."""
    return db.query(Agent).filter(Agent.id == agent_id).first()


def list_agents(db: Session, owner_id: Optional[str] = None) -> list[Agent]:
    """List all agents, optionally filtered by owner."""
    query = db.query(Agent)
    if owner_id:
        query = query.filter(Agent.owner_id == owner_id)
    return query.all()
