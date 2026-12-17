# Milestone 3 requirement traceability — honest build status

The authoritative source is the Smart Hospital Platform – Milestone 3 case study (17 Dec 2026). This table separates runnable local code from infrastructure or integration that still requires configuration and runtime evidence.

| Case-study requirement | Current evidence | Status |
|---|---|---|
| Shared common package: config, logging, telemetry, auth, outbox, messaging, errors | `backend/common/hospital_common/` | Implemented as reusable Python primitives; not yet adopted by the legacy core API everywhere |
| Identity service | `backend/services/identity_service/app.py` | Independent FastAPI container; local HMAC demo identities, not Entra ID/production IAM |
| API gateway | `backend/services/api_gateway/app.py` | Independent proxy for core `/api/*` and service `/svc/*` routes; Azure APIM not deployed |
| Nine business services | `backend/services/*_service/` | Nine independently runnable FastAPI containers, each with its own SQLite volume and generic CRUD/outbox. Domain-specific service behavior remains partly in the legacy core API; not yet a complete database-per-service migration |
| Seven agents | `backend/app/workflows.py` | Seven deterministic, bounded workflows; not LLM agents |
| Orchestrator | `POST /api/agents/orchestrate` | Deterministic intent router; no LangGraph execution graph |
| MCP | `backend/app/integrations.py`, `/api/mcp/tools/*` | Local MCP-style registry and tool invocation; not a protocol-compliant remote MCP server |
| RAG / knowledge | `knowledge_base.json`, `/api/knowledge/search` | Local lexical retrieval with source references; no Azure AI Search/vector embeddings |
| Guardrails and human approvals | triage safeguards, approval queue, prescription review gate | Partial; safety tests and clinical review remain required; never for real clinical decisions |
| Agent memory | `AgentMemory`, `/api/agents/memory` | User-scoped local preference memory; must not store patient-identifiable or clinical data |
| A2A | `/api/a2a/tasks` | Local A2A-style task envelope; not full interoperable A2A transport |
| Azure AI Foundry | configuration/documentation only | Not connected; requires Azure project, model deployment, credentials and SDK integration |
| React role workspaces | `frontend/src/App.tsx` | Patient, appointment, lab, pharmacy, prescription, bed, billing, approval, agent, knowledge, events, audit and integration actions call APIs. Frontend production build is not verified in this environment |
| Events / outbox | core SQL outbox, service-local outboxes, event schemas | Local durable outbox records; no Azure Service Bus relay, consumers, DLQ replay, saga or idempotent broker processing yet |
| Docker Compose | `docker-compose.yml` | 16 service definitions including DB, UI, 11 platform containers, Prometheus and Grafana; Docker runtime unavailable here, so not executed |
| Bicep / Azure | `infra/azure/` | Foundation resources only; no complete Container Apps/APIM/Postgres/Service Bus/Key Vault/AI Search deployment and no cloud deployment evidence |
| Monitoring | Prometheus config, six Grafana dashboard JSONs, alerts, queries and runbook | Starter pack exists; live dashboard screenshots, distributed tracing, full metrics, action-group delivery and incident drill not verified |
| CI/CD | `.github/workflows/ci.yml` | Pipeline definition exists; not run in the user's GitHub repository |
| Tests | `backend/tests/` | 28 backend tests pass locally; not full acceptance, load, fault-injection or privacy suite |
| Agent evaluation | `tests/agent-evaluation/data/` and `run_evaluation.py` | 350 golden-task response smoke checks pass; this is not a semantic quality evaluation. Diagnosis/red-flag/privacy/injection sets are prepared but not all executed against a full model runtime |
| Submission evidence | `docs/evidence/` | Local test report only; no Azure screenshots, live monitoring evidence, incident drill evidence or demo recording |

## Remaining critical gaps

1. Move each service's actual business domain logic and schema into its own service and database; replace generic CRUD with domain-specific contracts.
2. Implement Service Bus topic publishing/consumers, retries, DLQ, idempotency, trace context and admission/discharge saga.
3. Add complete EMR encounter lifecycle, doctor availability, waiting list, check-in, reminders, claim PDF and service-specific OpenAPI contracts.
4. Implement real MCP and A2A transports, LangGraph orchestration, Azure OpenAI, Azure AI Search RAG, Foundry Agent Service, prompt-injection controls and evaluation.
5. Complete OpenTelemetry traces/logs/metrics and six dashboards with live data; run all five end-to-end scenarios and five incident drills.
6. Complete Azure Bicep, CI/CD deployment, secrets/managed identities and deploy to a subscription.
7. Run Docker Compose and the frontend build on a machine with Docker and npm registry access; capture evidence.

**Safety:** Synthetic data only. This is a training demonstration, not a clinical system. No AI output is a diagnosis, prescription or clinical decision.
