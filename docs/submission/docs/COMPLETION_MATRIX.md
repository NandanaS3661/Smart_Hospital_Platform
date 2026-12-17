# Completion Matrix

| Workstream | Local package status | External/runtime evidence still required |
|---|---|---|
| React frontend | Role-aware React workspace source; API-backed create/update/review/dispense/check-in/claim/agent/memory actions | npm production build, browser QA for each role and button, accessibility checks |
| Core API | Functional synthetic patient, appointment, lab, pharmacy, prescription, bed, billing, approvals, audit and outbox endpoints | Full domain coverage, migration tests, concurrency and security validation |
| Common package | Config, JSON logging, Prometheus helpers, HMAC auth, event envelope, local outbox and domain errors | Adopt consistently across all services; OpenTelemetry SDK and App Insights exporter |
| Identity | Independent FastAPI demo identity service; shared token format with core API | Entra ID, production password storage, MFA, managed identity, secret rotation |
| Gateway | Independent FastAPI reverse proxy to identity/core API and nine service APIs | APIM, rate limits, JWT policy at gateway, internal ingress, resilience and contract tests |
| Nine business services | Nine independent FastAPI containers, separate SQLite volumes, generic CRUD/outbox/health/metrics | Complete domain-specific service implementations, PostgreSQL database/schema per service, migrations, ownership, API/event contract tests |
| Events | Core and service-local outbox tables; event schemas/catalogue; patient, appointment, lab, prescription and discharge event writes | Azure Service Bus publisher/consumer, retry/backoff, DLQ replay, idempotency, trace propagation and saga |
| Seven agents | Deterministic workflows with human review and red-flag escalation | Real LLM agents, LangGraph, tool scopes, semantic evaluation and safety validation |
| MCP/A2A | Local MCP-style tool registry and A2A-style task envelope | Protocol-compliant MCP servers, A2A transport, identity propagation and interoperability tests |
| RAG/memory/Foundry | Local lexical source-labelled retrieval and user-scoped preference memory | Azure AI Search vector index, embeddings, prompt-injection defense, Foundry Agent Service and memory checkpointer |
| Monitoring | Prometheus scrape config, service metrics/health, six Grafana dashboards, starter alerts/query pack/runbook | OTel distributed traces, domain SLO metrics, live dashboards, action-group delivery, privacy search, incident drills |
| Azure | Bicep foundation for ACR, Container Apps environment, PostgreSQL, Service Bus, Key Vault, AI Search, OpenAI account and monitoring | Bicep compile/what-if/deploy, APIM, Storage, identities/roles, app deployments, model deployments and full network/security setup |
| CI/CD | CI tests/evaluation/OpenAPI export; manual Azure foundation/image workflow | Configure OIDC variables/secrets and run pipeline in user's GitHub/Azure environment; deploy all services and smoke test |
| Tests/evaluation | 28 backend tests; 350 golden-task response-presence checks; diagnosis/red-flag/privacy/injection data sets | Full 50-per-agent semantic evaluation, safety/privacy/injection execution, load tests, fault injection and measured SLO report |
| Evidence/demo | Local verification report and scripted smoke test | Docker/Compose run, live screenshots, five complete E2E scenarios, five incident drills, post-incident review and demo recording |

Do not mark external/runtime evidence complete until it has actually been produced.
