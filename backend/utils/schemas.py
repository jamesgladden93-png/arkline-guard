"""
utils/schemas.py
----------------
Pydantic v2 schemas for request validation and response serialization.
Keeping all schemas in one file keeps the MVP simple; split by domain as needed.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Agent schemas
# ---------------------------------------------------------------------------

class AgentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    owner_id: str = Field(..., min_length=1, max_length=128)
    platform: str = Field(..., min_length=1, max_length=64)
    permissions: list[str] = Field(default_factory=list)


class AgentResponse(BaseModel):
    id: str
    name: str
    owner_id: str
    platform: str
    permissions: list[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Access-check schemas
# ---------------------------------------------------------------------------

class AccessCheckRequest(BaseModel):
    agent_id: str = Field(..., min_length=1)
    action: str = Field(..., min_length=1)
    resource: str = Field(..., min_length=1)
    request_metadata: Optional[dict[str, Any]] = Field(default_factory=dict, alias="metadata")

    model_config = {"populate_by_name": True}


class AccessCheckResponse(BaseModel):
    decision: Literal["allow", "deny", "require_approval"]
    confidence_score: float
    reason: str


# ---------------------------------------------------------------------------
# Audit log schemas
# ---------------------------------------------------------------------------

class AuditLogResponse(BaseModel):
    id: str
    agent_id: str
    action: str
    resource: str
    timestamp: datetime
    decision: str
    confidence_score: float
    extra_metadata: Optional[dict[str, Any]] = Field(None, serialization_alias="metadata")

    model_config = {"from_attributes": True, "populate_by_name": True}
