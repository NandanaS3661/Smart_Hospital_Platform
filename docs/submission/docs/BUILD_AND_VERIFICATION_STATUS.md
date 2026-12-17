# Build and verification status — 17 December 2026

## Added in this build

- Shared `hospital_common` package: environment config, JSON logging, Prometheus helpers, HMAC token helpers, event envelopes, local outbox helper and domain error type.
- Independent FastAPI entrypoints for identity, gateway and nine business service containers. Business services have separate SQLite data volumes, generic record CRUD, health/metrics endpoints and local outbox.
- Gateway routes core `/api/*` calls to the core API and `/svc/{service}/*` calls to the corresponding service container.
- Seven bounded deterministic agent workflows, deterministic orchestrator, local lexical knowledge retrieval, MCP-style tools, A2A-style task submission and user-scoped preference memory.
- Critical lab escalation creates an outbox event and approval; appointment check-in emits an event; admission/discharge updates bed state and emits discharge event; prescriptions cannot be dispensed until human approval; inventory decrements on dispense; invoice claim pre-check lists missing documents.
- Frontend additions for prescription review/dispense, critical lab escalation, claim pre-check and agent memory.
- Golden-task data set (50 cases per agent) plus diagnosis, emergency red-flag, privacy and injection review sets.

## Verification actually performed in this environment

- `python -m py_compile` across backend, common library, service entrypoints and tests: passed.
- `pytest -q` in `backend`: **28 passed**.
- `tests/agent-evaluation/run_evaluation.py`: **350/350** deterministic response-presence checks passed (100%). This checks response presence only, not semantic correctness or safety quality.
- `tests/e2e/run_local_scenarios.py`: four local API workflow slices passed (booking/check-in, prescription/pharmacy/billing, critical lab escalation, bed discharge/claim); surge/fault-injection scenario is explicitly not run.
- 12 OpenAPI JSON contracts exported and validated.
- Docker Compose YAML parsed successfully: 16 services found.
- TypeScript/JSX syntax check with global `tsc`: no JSX syntax errors; dependency/type resolution reports missing React/Vite packages.
- OpenAPI export: core API, identity, gateway and nine service JSON contracts generated under `docs/openapi/services/`.

## Not verified / not claimed

- Docker images, Compose startup, health checks, inter-container routing and database volumes: Docker CLI is unavailable here.
- React/Vite production build: npm dependency installation timed out and the packages are not cached.
- Azure deployment, Azure AI Foundry, Azure OpenAI, AI Search, APIM, Service Bus, Key Vault, ACR, managed identities and Application Insights: no subscription credentials or cloud deployment performed.
- Live Grafana dashboards, distributed traces, alert delivery, load targets, full five end-to-end scenarios against the containerized/deployed platform, incident drills, privacy red-team tests and demo recording: not performed.

## Local run

PowerShell:

```powershell
Copy-Item .env.example .env
# Edit .env and replace all demo secrets before any shared environment.
docker compose up --build -d
docker compose ps
```

Open frontend: `http://localhost:5173` (API Gateway: `http://localhost:8011`; core API: `http://localhost:8000`; Prometheus: `http://localhost:9090`; Grafana: `http://localhost:3000`).

Demo accounts: `admin / Admin@123`, `doctor / Doctor@123`, `nurse / Nurse@123`, `patient / Patient@123`, `pharmacist / Pharmacist@123`, `billing / Billing@123`, `receptionist / Receptionist@123`, `lab / Lab@123`. Local-only credentials; change them before sharing or deployment.

The frontend uses the API gateway by default in Compose. For local non-Docker development, set `VITE_API_BASE_URL=http://localhost:8000` and run the backend and frontend separately.
