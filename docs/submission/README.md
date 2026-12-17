# CareSphere — Smart Hospital Platform | Milestone 3

A synthetic-data training implementation of the Smart Hospital Platform case study. The repository now includes a React role workspace, a FastAPI core API, an identity service, an API gateway, nine independently runnable business-service containers, a shared Python common package, seven deterministic agent workflows, a simple orchestrator, local RAG-style retrieval, MCP-style tools, A2A-style task envelopes, approvals, a local outbox, Prometheus/Grafana starter monitoring, tests, OpenAPI exports, Bicep foundation resources and CI workflows.

> **Training project only.** Use synthetic data only. This is not a medical device. AI workflows do not diagnose, prescribe, interpret results or make clinical decisions. Clinical and medication actions require authorised human review.

## Run the full local stack (Windows / PowerShell)

1. Install Docker Desktop and start it.
2. Extract the ZIP and open the project folder in VS Code.
3. In the project root:

```powershell
Copy-Item .env.example .env
# Replace demo secrets in .env before sharing the environment.
docker compose up --build -d
docker compose ps
python scripts/smoke_test.py
```

The backend seeds synthetic demo records on startup. To follow logs:

```powershell
docker compose logs -f backend api-gateway frontend
```

Stop the stack with `docker compose down`. Add `-v` only if you intentionally want to delete the local databases and Grafana data.

## URLs

| Component | URL |
|---|---|
| React role workspace | http://localhost:5173 |
| API Gateway | http://localhost:8011/health |
| Core API Swagger | http://localhost:8000/docs |
| Identity service | http://localhost:8010/health |
| Patient service | http://localhost:8012/docs |
| Doctor service | http://localhost:8013/docs |
| Appointment service | http://localhost:8014/docs |
| EMR service | http://localhost:8015/docs |
| Lab service | http://localhost:8016/docs |
| Pharmacy service | http://localhost:8017/docs |
| Billing service | http://localhost:8018/docs |
| Bed/Ward service | http://localhost:8019/docs |
| Notification service | http://localhost:8020/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

The UI calls the gateway on port 8011. The gateway forwards core `/api/*` calls to the core API and `/svc/{service}/*` to the independent service containers. Each business service has its own SQLite volume and generic record CRUD/outbox API. Its full domain logic is not yet extracted from the core API; see `docs/REQUIREMENT_TRACEABILITY.md`.

## Demo accounts

Local-only examples. Change passwords and signing secrets before sharing or deploying.

| Username | Password | Role |
|---|---|---|
| admin | Admin@123 | Admin |
| doctor | Doctor@123 | Doctor |
| nurse | Nurse@123 | Nurse |
| patient | Patient@123 | Patient |
| pharmacist | Pharmacist@123 | Pharmacist |
| billing | Billing@123 | Billing |
| receptionist | Receptionist@123 | Receptionist |
| lab | Lab@123 | Lab technician |

The frontend provides role-specific shortcuts and workflows for patient registration, appointments/check-in, lab orders/critical escalation, pharmacy inventory, prescription review/dispensing, bed assignment/release, billing/claim pre-check, approvals, agent workflows, knowledge search, memory, events and audit.

## Local development without Docker

Backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH = ".;common"
python -m app.seed
uvicorn app.main:app --reload --port 8000
```

Frontend (in a second terminal):

```powershell
cd frontend
$env:VITE_API_BASE_URL = "http://localhost:8000"
npm install
npm run dev
```

## Tests and generated contracts

```powershell
cd backend
pytest -q
cd ..
python tests/agent-evaluation/run_evaluation.py
python scripts/export_openapi.py
python scripts/smoke_test.py
```

OpenAPI exports are in `docs/openapi/services/`. The 350-case golden-task runner currently checks that each deterministic workflow returns a response; it is not a semantic LLM-quality evaluation. Separate diagnosis, emergency red-flag, privacy and prompt-injection sets are in `tests/agent-evaluation/data/` and still need full red-team execution.

## Architecture and honest implementation status

- Shared primitives: `backend/common/hospital_common/`.
- Identity and gateway: `backend/services/identity_service/`, `backend/services/api_gateway/`.
- Nine independent service entrypoints: `backend/services/*_service/`.
- Core business API and UI facade: `backend/app/` and `frontend/`.
- Seven deterministic workflows, orchestrator, local knowledge retrieval, MCP-style registry, A2A-style task envelope and user-scoped preference memory: `backend/app/`.
- Local transactional outbox records and event schemas: `messaging/`.
- Monitoring starter pack: `monitoring/`.
- Azure Bicep and manual deployment workflow: `infra/azure/`, `.github/workflows/deploy-azure.yml`.

Important gaps remain: the nine service containers expose a generic bounded-context CRUD scaffold rather than all final domain workflows; the local outboxes are not relayed through Azure Service Bus; real MCP/A2A protocol transports, LangGraph, Azure OpenAI, Azure AI Search and Foundry Agent Service are not connected; OpenTelemetry distributed tracing and live monitoring evidence are incomplete; Azure Container Apps deployment and incident drills have not been run. Docker/Compose and the frontend production build must be verified on a machine with Docker and npm registry access. Do not present the cloud deployment or full case-study acceptance as complete yet.

See `docs/BUILD_AND_VERIFICATION_STATUS.md`, `docs/REQUIREMENT_TRACEABILITY.md`, `docs/COMPLETION_MATRIX.md`, and `docs/submission/` before submission.

## Safety and privacy

Use synthetic names, phone numbers and records only. Never put patient names, contact details, clinical notes, access tokens or secrets in logs or telemetry. Local notification delivery is mocked. The demo agent layer is not suitable for real patient care.
