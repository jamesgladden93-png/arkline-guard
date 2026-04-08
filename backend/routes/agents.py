"""
routes/agents.py
----------------
Endpoints for registering and retrieving AI agents.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database.db import get_db
from services import agent_service
from utils.schemas import AgentCreate, AgentResponse

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.post("/", response_model=AgentResponse, status_code=201)
def register_agent(payload: AgentCreate, db: Session = Depends(get_db)):
    """Register a new AI agent in the system."""
    agent = agent_service.create_agent(
        db=db,
        name=payload.name,
        owner_id=payload.owner_id,
        platform=payload.platform,
        permissions=payload.permissions,
    )
    return agent


@router.get("/", response_model=list[AgentResponse])
def list_agents(
    owner_id: str | None = Query(default=None, description="Filter by owner"),
    db: Session = Depends(get_db),
):
    """List all registered agents, optionally filtered by owner_id."""
    return agent_service.list_agents(db=db, owner_id=owner_id)


@router.get("/{agent_id}", response_model=AgentResponse)
def get_agent(agent_id: str, db: Session = Depends(get_db)):
    """Retrieve a single agent by its UUID."""
    agent = agent_service.get_agent(db=db, agent_id=agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found.")
    return agent
