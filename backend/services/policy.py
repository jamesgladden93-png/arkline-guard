"""
services/policy.py
------------------
Minimal policy engine for MVP.

Rules (hardcoded, easy to replace with DB-driven rules later):
  - Actions in SENSITIVE_ACTIONS → require_approval (even if permitted)
  - Action NOT in agent.permissions → deny
  - Otherwise → allow

confidence_score reflects how deterministic the decision is:
  1.0  = hard deny (action not permitted at all)
  0.85 = require_approval (action permitted but sensitive)
  0.95 = allow (action explicitly permitted and not sensitive)
"""

from typing import Any

SENSITIVE_ACTIONS: set[str] = {
    "send_email",
    "access_sensitive_data",
}


def evaluate(
    agent_permissions: list[str],
    action: str,
    resource: str,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Evaluate an access request against agent permissions and policy rules.

    Returns a dict with keys: decision, confidence_score, reason.
    """
    permissions = set(agent_permissions or [])

    # Rule 1: Action not in agent's permission list → hard deny
    if action not in permissions:
        return {
            "decision": "deny",
            "confidence_score": 1.0,
            "reason": f"Action '{action}' is not in the agent's permission set.",
        }

    # Rule 2: Action is permitted but flagged as sensitive → require approval
    if action in SENSITIVE_ACTIONS:
        return {
            "decision": "require_approval",
            "confidence_score": 0.85,
            "reason": (
                f"Action '{action}' is permitted but requires human approval "
                "because it is classified as a sensitive operation."
            ),
        }

    # Rule 3: Action is permitted and not sensitive → allow
    return {
        "decision": "allow",
        "confidence_score": 0.95,
        "reason": f"Action '{action}' is explicitly permitted for this agent.",
    }
