"""
arkline.py
----------
Minimal Python SDK for Arkline Guard.

Usage:
    from arkline import ArklineClient, check_access

    # Simple one-shot helper (uses default localhost base URL)
    result = check_access("agent-uuid", "read_file", "s3://bucket/report.csv")
    print(result)  # {'decision': 'allow', 'confidence_score': 0.95, 'reason': '...'}

    # Client with custom base URL (e.g., production)
    client = ArklineClient(base_url="https://api.yourcompany.com")
    result = client.check_access("agent-uuid", "send_email", "user@example.com")
"""

from __future__ import annotations

from typing import Any, Optional

import requests

_DEFAULT_BASE_URL = "http://localhost:8000"


class ArklineClient:
    """
    Thin HTTP client for the Arkline Guard API.

    Parameters
    ----------
    base_url : str
        Base URL of the running Arkline Guard backend.
    timeout : int
        Request timeout in seconds (default: 10).
    """

    def __init__(
        self,
        base_url: str = _DEFAULT_BASE_URL,
        timeout: int = 10,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    # ------------------------------------------------------------------
    # Access control
    # ------------------------------------------------------------------

    def check_access(
        self,
        agent_id: str,
        action: str,
        resource: str,
        metadata: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """
        Ask Arkline Guard whether an agent may perform an action on a resource.

        Returns
        -------
        dict with keys:
            decision        : "allow" | "deny" | "require_approval"
            confidence_score: float
            reason          : str
        """
        payload = {
            "agent_id": agent_id,
            "action": action,
            "resource": resource,
            "metadata": metadata or {},
        }
        response = requests.post(
            f"{self.base_url}/check-access",
            json=payload,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    # ------------------------------------------------------------------
    # Agent management
    # ------------------------------------------------------------------

    def register_agent(
        self,
        name: str,
        owner_id: str,
        platform: str,
        permissions: list[str],
    ) -> dict[str, Any]:
        """Register a new AI agent and return its record."""
        payload = {
            "name": name,
            "owner_id": owner_id,
            "platform": platform,
            "permissions": permissions,
        }
        response = requests.post(
            f"{self.base_url}/agents/",
            json=payload,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def get_agent(self, agent_id: str) -> dict[str, Any]:
        """Retrieve a registered agent by UUID."""
        response = requests.get(
            f"{self.base_url}/agents/{agent_id}",
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def list_agents(self, owner_id: Optional[str] = None) -> list[dict[str, Any]]:
        """List all agents, optionally filtered by owner_id."""
        params = {}
        if owner_id:
            params["owner_id"] = owner_id
        response = requests.get(
            f"{self.base_url}/agents/",
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    # ------------------------------------------------------------------
    # Audit logs
    # ------------------------------------------------------------------

    def get_logs(self, limit: int = 100) -> list[dict[str, Any]]:
        """Retrieve the most recent audit log entries."""
        response = requests.get(
            f"{self.base_url}/logs/",
            params={"limit": limit},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def get_agent_logs(
        self, agent_id: str, limit: int = 100
    ) -> list[dict[str, Any]]:
        """Retrieve audit log entries for a specific agent."""
        response = requests.get(
            f"{self.base_url}/logs/agent/{agent_id}",
            params={"limit": limit},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()


# ---------------------------------------------------------------------------
# Module-level convenience function (uses default localhost URL)
# ---------------------------------------------------------------------------

_default_client = ArklineClient()


def check_access(
    agent_id: str,
    action: str,
    resource: str,
    metadata: Optional[dict[str, Any]] = None,
    base_url: str = _DEFAULT_BASE_URL,
) -> dict[str, Any]:
    """
    One-liner access check against a running Arkline Guard instance.

    Example
    -------
    >>> from arkline import check_access
    >>> check_access("my-agent-uuid", "read_file", "s3://bucket/data.csv")
    {'decision': 'allow', 'confidence_score': 0.95, 'reason': '...'}
    """
    client = ArklineClient(base_url=base_url)
    return client.check_access(agent_id, action, resource, metadata)
