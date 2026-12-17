# Implementation Status — Smart Hospital Platform

This archive is a **local training implementation** of the Smart Hospital Platform–Milestone 3 case study. It is not a production hospital system or a verified Azure deployment.

## Implemented in source
- Shared `hospital_common` package for config, JSON logging, Prometheus counters/histograms, HMAC auth helpers, event envelopes, local outbox and domain errors.
- Identity FastAPI service and API gateway as independent containers. The gateway routes `/api/*` to the core API (auth routes to identity) and `/svc/*` to business service containers.
- Nine independently runnable business service containers with separate SQLite volumes, generic CRUD, health/metrics endpoints and local outboxes. Their complete domain logic and service-owned PostgreSQL schemas have not all been extracted from the core API.
- Core API with synthetic patient, appointment, lab, medicine, prescription, bed, invoice, approval, audit, outbox and user-scoped agent-memory records.
- Appointment slot uniqueness and HTTP 409 conflict response; appointment check-in; patient registration and check-in events; critical lab escalation to outbox and approval; prescription approval-before-dispense and inventory decrement; bed admission/discharge events; invoice claim pre-check.
- Role-aware React workspace with functional API-backed actions for the workflows above, role shortcuts, agent runner, knowledge search, agent memory, event/audit and integration panels.
- Seven deterministic workflows, deterministic orchestrator, local lexical knowledge retrieval, MCP-style local tool registry, A2A-style task envelope and human approval gates.
- Event schemas/catalogue, OpenAPI exports, 350 golden-task response smoke cases, safety review prompt sets, Prometheus/Grafana starter monitoring, CI and manual Azure foundation/image workflow.

## Not production-complete / external prerequisites
- Service domain logic still partly lives in one core FastAPI app; generic service CRUD scaffolds are not substitutes for complete bounded-context services with independent migrations, domain validation and contracts.
- No real Azure Service Bus relay/consumers, retry/DLQ processing, idempotent broker consumers or saga orchestration.
- No protocol-compliant MCP/A2A transport, LangGraph runtime, Azure OpenAI model calls, Azure AI Search vector index or Foundry Agent Service connection. The current agents are deterministic.
- The included Bicep provisions a cloud foundation subset (ACR, Container Apps environment, PostgreSQL, Service Bus namespace/topic, Key Vault, AI Search, Azure OpenAI account, Log Analytics and App Insights). It does not deploy all Container Apps, APIM, Blob Storage, managed identities/role assignments, Foundry agents, model deployments or complete private networking/secrets.
- Monitoring has service health/metrics and six dashboard templates plus starter alerts; full OpenTelemetry distributed traces, business metrics, live screenshots, action-group delivery and incident drills remain unverified.
- Frontend production build, Docker Compose runtime, Bicep deployment, cloud deployment, load/security/resilience drills and demo recording were not run in this environment.

## Verification currently available
See `docs/BUILD_AND_VERIFICATION_STATUS.md` and `docs/evidence/verification-report.md` for the latest reproducible results. Never mark a cloud deployment, frontend build, live monitoring screenshot, incident drill or full case-study acceptance complete without evidence.

## Safety
Synthetic data only. This is an educational demonstration, not a clinical system. Agents do not diagnose, prescribe, interpret results or autonomously approve clinical actions. Clinicians and pharmacists remain responsible for decisions.
