# Arkline Guard

**IAM + Governance Control Layer for AI Agents**

Arkline Guard is a lightweight, developer-first access control and audit platform for AI agents. It answers the question legacy IAM cannot: *"What is this agent about to do — and should it be allowed to do it right now?"*

Built for teams using **n8n, Flowise, LangChain, and MCP-based workflows** who need production-grade guardrails without enterprise bloat.

---

## Why Arkline Guard?

Legacy IAM (Okta, Azure AD, CyberArk) was built for humans. It asks **"who are you?"** at login time and assumes predictable behavior. AI agents break every one of those assumptions — they operate at machine speed, chain tools autonomously, and can cause real damage if left ungoverned.

Arkline Guard asks a different question: **"What are you about to do, and should you be allowed to do it right now?"**

| Feature | Legacy IAM | Arkline Guard |
|---|---|---|
| Designed for | Human logins | AI agent actions |
| Evaluation | At login time | At every action, in real time |
| Permissions | Roles (admin, reader) | Explicit action-level (`send_email`, `delete_file`) |
| Sensitive actions | Allow or deny | **Allow / Deny / Require Human Approval** |
| Audit trail | Periodic reviews | Immutable log of every decision |

---

## Features

- **Agent Registry** — Register and manage AI agents with explicit permission sets
- **Real-Time Access Control** — Every agent action is evaluated against policy before execution
- **3-Tier Decision Engine** — `allow`, `deny`, or `require_approval` per action
- **Immutable Audit Logs** — Every decision logged with timestamp, agent, action, resource, and confidence score
- **Python SDK** — Drop-in client for any Python-based agent framework
- **OpenAPI Docs** — Interactive API documentation at `/docs`

---

## Quick Start

### Option 1: Docker Compose (Recommended)

```bash
git clone https://github.com/YOUR_USERNAME/arkline-guard.git
cd arkline-guard
docker compose up
```

API is live at `http://localhost:8000`
Interactive docs at `http://localhost:8000/docs`

### Option 2: Local Python

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

---

## Project Structure

```
arkline_guard/
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── backend/
│   ├── main.py                # FastAPI entry point
│   ├── requirements.txt
│   ├── database/
│   │   └── db.py              # SQLite + PostgreSQL support via DATABASE_URL
│   ├── models/
│   │   ├── agent.py           # Agent ORM model
│   │   └── log.py             # AuditLog ORM model
│   ├── routes/
│   │   ├── access.py          # POST /check-access
│   │   ├── agents.py          # GET/POST /agents
│   │   └── logs.py            # GET /logs
│   ├── services/
│   │   ├── agent_service.py
│   │   ├── log_service.py
│   │   └── policy.py          # Policy engine
│   └── utils/
│       └── schemas.py         # Pydantic schemas
└── sdk/
    └── arkline.py             # Python SDK
```

---

## API Overview

### Register an Agent

```bash
curl -X POST http://localhost:8000/agents/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Automation Bot",
    "owner_id": "user-001",
    "platform": "n8n",
    "permissions": ["read_file", "write_file", "send_email"]
  }'
```

### Check Access

```bash
curl -X POST http://localhost:8000/check-access \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "<AGENT_ID>",
    "action": "send_email",
    "resource": "ceo@company.com",
    "metadata": {}
  }'
```

Response:
```json
{
  "decision": "require_approval",
  "confidence_score": 0.85,
  "reason": "Action 'send_email' requires human approval.",
  "agent_id": "<AGENT_ID>",
  "action": "send_email"
}
```

### View Audit Logs

```bash
curl http://localhost:8000/logs/agent/<AGENT_ID>
```

---

## Python SDK

```python
from sdk.arkline import ArklineClient

client = ArklineClient(base_url="https://your-deployment.railway.app")

# Register an agent
agent = client.register_agent(
    name="Research Bot",
    owner_id="user-42",
    platform="flowise",
    permissions=["read_file", "fetch_url", "send_email"]
)

# Check access before every action
result = client.check_access(agent["id"], "send_email", "team@company.com")
print(result["decision"])  # allow | deny | require_approval

# View audit trail
logs = client.get_agent_logs(agent["id"])
```

---

## Decision Logic

| Scenario | Decision | Confidence |
|---|---|---|
| Action not in agent's permissions | `deny` | 1.0 |
| Action is `send_email` or `access_sensitive_data` | `require_approval` | 0.85 |
| Action in permissions, not sensitive | `allow` | 0.95 |

To customize sensitive actions, edit `backend/services/policy.py`.

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./arkline_guard.db` | Database connection string |
| `PORT` | `8000` | Port to listen on (set automatically by Railway) |

---

## Deploying to Railway

1. Push this repo to GitHub
2. Go to [railway.app](https://railway.app) and create a new project
3. Select **Deploy from GitHub repo** and choose this repository
4. Add a **PostgreSQL** plugin from the Railway dashboard
5. Railway will automatically set `DATABASE_URL` — no manual config needed
6. Your live URL will appear in the Railway dashboard within ~2 minutes

---

## Roadmap

- [ ] Data-driven policy engine (policies stored in DB, not code)
- [ ] Human approval workflow with webhook/Slack notifications
- [ ] Web dashboard (agent management, audit log viewer, approval queue)
- [ ] n8n community node
- [ ] Flowise plugin
- [ ] LangChain callback handler
- [ ] Policy-as-Code (YAML/JSON rule definitions)
- [ ] Multi-tenancy and API key authentication

---

## License

MIT — free to use, self-host, and modify.

---

*Built with FastAPI, SQLAlchemy, and Pydantic.*
