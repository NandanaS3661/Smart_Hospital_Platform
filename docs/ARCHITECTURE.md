# Architecture

## Target logical architecture

```mermaid
flowchart TB
  UI[React Patient and Staff Portal] --> GW[API Gateway / APIM]
  GW --> IAM[Identity and Access]
  GW --> SVC[Hospital Business Services]
  SVC --> DB[(Service-owned PostgreSQL databases)]
  SVC --> BUS[Azure Service Bus Topics]
  BUS --> SUB[Subscriptions / Retry / DLQ]
  AG[Agent Orchestrator] --> MCP[MCP Governed Tools]
  AG <--> A2A[Agent-to-Agent Tasks]
  AG --> AOAI[Azure OpenAI]
  AG --> SEARCH[Azure AI Search RAG]
  SVC --> OTEL[OpenTelemetry]
  AG --> OTEL
  OTEL --> MON[Azure Monitor / App Insights / Log Analytics]
```

## Intended service boundaries

| Service | Owns | Example API responsibility |
|---|---|---|
| Identity & Access | identities, roles, sessions | issue/validate tokens, authorize requests |
| Patient | demographics and patient references | register/search patients |
| Doctor/Staff | staff profiles, departments, schedules | staff and availability |
| Appointment | slots and bookings | search/book/reschedule/cancel |
| EMR | encounters and clinical documents | record encounter, retrieve history |
| Laboratory | orders, results, reference ranges | order test, record result, flag critical |
| Pharmacy/Inventory | medicine catalogue, stock, dispensing | stock check and dispensing workflow |
| Billing/Insurance | charges, invoices, claim checks | invoice and claim pre-check |
| Bed/Ward | wards, beds, admission state | assign/release beds |
| Notification | delivery requests and delivery status | reminders and updates |
| API Gateway | routing and edge policies | JWT validation, throttling, versioning |

## Communication decisions
- Use synchronous REST for queries and actions where the user needs an immediate response (for example, searching appointment slots).
- Use asynchronous domain events for facts that other domains need to react to (for example, `AppointmentBooked`).
- Use an outbox in the same transaction as a domain write to avoid a database/event dual-write gap.
- Consumers must be idempotent because broker delivery can be at least once.
- Use a saga for cross-service workflows; do not use distributed database transactions.
- Carry correlation and trace context across HTTP and message envelopes.
- Agents call governed service tools through MCP; agents delegate tasks through A2A. Clinical actions remain approval-gated.

## Current executable implementation boundary

The local Compose design now defines an identity container, an API gateway, the core FastAPI business API, and nine independently runnable business-service containers. Each business-service container has a separate SQLite volume, generic record CRUD, health/metrics endpoints and a local outbox. The gateway proxies the main `/api/*` endpoints to the core API (auth to identity) and `/svc/{service}/*` to the individual service containers.

This is an intermediate modularization: the complete domain logic and final PostgreSQL schema/migrations have not yet been extracted into each bounded context. Several business workflows still execute in the core FastAPI API. Local outbox records are not yet relayed through Azure Service Bus. The agent workflows are deterministic and use local lexical retrieval; Azure OpenAI, Azure AI Search, LangGraph, protocol-compliant MCP/A2A and Foundry Agent Service are not connected. See `REQUIREMENT_TRACEABILITY.md` and `BUILD_AND_VERIFICATION_STATUS.md` for the exact implemented/pending boundary.
