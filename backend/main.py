"""
main.py
-------
Arkline Guard — IAM + Governance Control Layer for AI Agents
FastAPI application entry point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database.db import Base, engine
from models import Agent, AuditLog  # noqa: F401 — ensures tables are registered
from routes import agents, access, logs

# ---------------------------------------------------------------------------
# Create all tables on startup (idempotent)
# ---------------------------------------------------------------------------
Base.metadata.create_all(bind=engine)

# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Arkline Guard",
    description=(
        "IAM + Governance Control Layer for AI Agents. "
        "Registers agents, enforces permissions, logs every action."
    ),
    version="0.1.0",
)

# Allow all origins for MVP; tighten in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(agents.router)
app.include_router(access.router)
app.include_router(logs.router)


@app.get("/", tags=["Health"])
def health_check():
    """Liveness probe."""
    return {"status": "ok", "service": "Arkline Guard", "version": "0.1.0"}
