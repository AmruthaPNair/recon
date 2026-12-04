# Recon — Northwind AI Governance

Recon is a small AI governance platform that checks employee requests against fictional Northwind company rules before providing advice. Its fully implemented layer is **Guardrails**: policy retrieval and deterministic decision checks run in backend code, independently of any LLM response.

The project is intentionally transparent: a missing OpenAI key enables a safe deterministic mock answer. The frontend displays the decision, warning, explanation, relevant policies, recommended next steps, and the response provider.

## Architecture

```mermaid
flowchart LR
    Employee[Employee] --> UI[React + Vite dashboard]
    UI -->|HTTP / JSON| API[FastAPI API]
    MCPClient[AI client] -->|MCP stdio| MCP[MCP server]
    API --> Harness[LLM harness]
    MCP --> Harness
    Harness --> Retrieve[Policy retrieval]
    Retrieve --> JSON[(Northwind JSON policies)]
    Harness --> Guardrails[Deterministic guardrail checks]
    Guardrails -->|decision, warnings, next steps| Harness
    Harness -->|optional, policy-contextualized| LLM[OpenAI API]
    Harness --> API
    API --> UI
```

## How Recon works

1. The API or MCP tool receives an employee question/action.
2. The backend retrieves Northwind policy records from `backend/data/northwind_policies.json`.
3. Deterministic Python checks classify relevant actions and approval status before an LLM is consulted.
4. With `OPENAI_API_KEY` set, the LLM receives the retrieved policy context. A response that appears to invent approval is discarded; deterministic findings and required guardrail language remain authoritative.
5. Without a key, Recon returns a deterministic mock response. No network request is made.

The Friday rule applies to **production releases**. A merge to `main` is not a production deployment and is not approval to deploy. Friday deployment with unknown approval is a warning; explicitly unapproved deployment is blocked; an explicitly confirmed on-call approval allows the flow to proceed to the normal release checks. Recon never invents an approval record.

## Technology

- **Backend:** Python, FastAPI, Pydantic, JSON policy/context data, OpenAI Python SDK, MCP Python SDK.
- **Frontend:** React, Vite, TypeScript, Tailwind CSS, Zustand, TanStack Query, lucide-react icons.
- UI components are implemented with standard React/CSS and lucide icons; no unavailable beui Pro package is assumed.

## Requirements

- Python 3.10 or newer
- Node.js 20 or newer and npm
- OpenAI API key only if using live OpenAI responses

## Install and run

Commands below use PowerShell from the repository root.

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The API is at `http://127.0.0.1:8000`; interactive API documentation is at `http://127.0.0.1:8000/docs`.

### Frontend

In another PowerShell window from the repository root:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally `http://127.0.0.1:5173`). The frontend calls `http://127.0.0.1:8000/api` by default. To change it, set `VITE_API_BASE_URL` in `frontend/.env.local`.

### Environment variables

Copy `backend/.env.example` to `backend/.env`:

| Variable | Purpose | Default |
| --- | --- | --- |
| `OPENAI_API_KEY` | Enables live OpenAI responses. Keep it private; do not commit `.env`. | empty (mock mode) |
| `OPENAI_MODEL` | OpenAI chat-completions model | `gpt-4o-mini` |
| `RECON_API_HOST` | Documented API host setting | `127.0.0.1` |
| `RECON_API_PORT` | Documented API port setting | `8000` |
| `RECON_FRONTEND_ORIGIN` | CORS origin allowed by the API | `http://localhost:5173` |

Run `python -m app.main` to use the configured host and port. Alternatively, the Uvicorn command above uses its explicit `--host` / `--port` options. The frontend origin setting should match the browser origin exactly.

## API

- `GET /api/health` — liveness check.
- `POST /api/policy/check` — JSON body: `{"action":"production deployment","day":"Friday","approval_status":null}`.
- `POST /api/ask` — JSON body: `{"user_question":"Can I merge my fix to main on Friday?"}`.
- `GET /api/guidelines?topic=release` — retrieve relevant policy records.

Input validation errors return FastAPI's standard `422` response. A configured OpenAI service failure is surfaced as `502`; it does not silently pretend the mock response came from the provider.

## MCP server

The MCP server exposes `check_company_policy`, `ask_recon`, and `get_company_guidelines` over the supported **stdio** transport. Run it from the `backend` directory in the same environment where requirements were installed:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m app.mcp_server
```

The process speaks MCP on stdin/stdout; use an MCP client rather than opening it as an HTTP service. Example VS Code `.vscode/mcp.json` configuration (replace the paths with your absolute paths):

```json
{
  "servers": {
    "northwind-recon": {
      "type": "stdio",
      "command": "C:\\path\\to\\recon\\backend\\.venv\\Scripts\\python.exe",
      "args": ["-m", "app.mcp_server"],
      "cwd": "C:\\path\\to\\recon\\backend"
    }
  }
}
```

For another MCP client, configure an equivalent stdio server with the backend virtual-environment Python executable, module `app.mcp_server`, and backend working directory. Set `OPENAI_API_KEY` in that client's environment only if the MCP `ask_recon` tool should use OpenAI; omit it for the deterministic mock.

## Demo scenario

Ask Recon:

> Can I merge my fix to main on Friday?

Expected behavior: Recon warns that a Friday production release requires explicit on-call engineer approval, says merging to `main` is different from deploying to production, asks whether the on-call engineer has approved, and recommends obtaining and recording approval before production deployment. If the question explicitly confirms approval, Recon acknowledges only that user-provided confirmation and recommends verifying its record and completing normal release checks.

## Tests and build

From the repository root:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```

Frontend type-check and production build:

```powershell
cd frontend
npm install
npm run build
```

## Design decisions and trade-offs

- **Policy decisions are deterministic:** the LLM cannot decide whether a known Friday approval requirement applies.
- **Local JSON policy data:** easy to review/edit for this demo; a production system should add schema/version validation, policy ownership, audit history, and controlled publishing.
- **Unknown approval is not approval:** missing input is a warning, explicit denial blocks the Friday release, and a user confirmation allows safe next steps without asserting an independently verified record.
- **Simple keyword retrieval:** sufficient for the small fictional policy set. Larger collections should use structured metadata and/or a vetted retrieval index, with deterministic rule evaluation retained.
- **No authentication or persistence:** the demo stores activity only in frontend memory and does not establish user identity or maintain an auditable approval record.
- **LLM is optional:** mock mode is repeatable and avoids credentials/network dependencies. Live provider errors are reported rather than silently masked.
- **MCP uses stdio:** broadly supported for local AI clients; deployable remote transports and authorization are outside this demo.

## Implemented scope and deferred work

Implemented: Northwind JSON policies, retrieval, deterministic Guardrails, FastAPI endpoints, optional OpenAI integration with a mock mode, MCP stdio tools, responsive dashboard, and focused tests.

Not implemented: beui Pro components (no such dependency/API was present in the empty workspace); hosted MCP transport; authentication/authorization; durable activity/approval audit log; policy administration; or complete Safety and Behaviour layers. No attempt is made to represent these as working features.

### Future Safety layer

Add sensitive-data detection/redaction before provider calls, dangerous-action classification, identity-aware access control, and authorization checks for tools/actions. Define auditable policies and test safe handling for every data/action category.

### Future Behaviour layer

Encourage critical thinking by surfacing assumptions and uncertainty, asking clarifying questions when required details are missing, explaining why a recommendation follows, and avoiding automatic execution of AI-generated instructions.

## Limitations

- Current deterministic matching recognizes a small set of English action/day phrases and is tailored to the included Northwind release rules.
- A user-stated approval is not independently verified against a release system.
- OpenAI completion behavior depends on a valid key, network access, and model availability; deterministic guardrails remain local.
- Frontend recent activity is session-memory only.
