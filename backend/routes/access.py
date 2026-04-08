"""
routes/access.py
----------------
Core enforcement endpoint: POST /check-access

Every call:
  1. Validates the agent exists.
  2. Runs the policy engine to produce a decision.
  3. Writes an immutable audit log entry.
  4. Returns the decision to the caller.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from services import agent_service, log_service
from services.policy import evaluate
from utils.schemas import AccessCheckRequest, AccessCheckResponse

router = APIRouter(tags=["Access Control"])


@router.post("/check-access", response_model=AccessCheckResponse)
def check_access(payload: AccessCheckRequest, db: Session = Depends(get_db)):
    """
    Evaluate whether an agent is allowed to perform an action on a resource.

    Returns one of: allow | deny | require_approval
    """
    # 1. Resolve agent
    agent = agent_service.get_agent(db=db, agent_id=payload.agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found.")

    # 2. Evaluate policy
    result = evaluate(
        agent_permissions=agent.permissions,
        action=payload.action,
        resource=payload.resource,
        metadata=payload.request_metadata,
    )

    # 3. Persist audit log (always, regardless of decision)
    log_service.write_log(
        db=db,
        agent_id=payload.agent_id,
        action=payload.action,
        resource=payload.resource,
        decision=result["decision"],
        confidence_score=result["confidence_score"],
        metadata=payload.request_metadata,
    )

    # 4. Return decision
    return AccessCheckResponse(**result)
