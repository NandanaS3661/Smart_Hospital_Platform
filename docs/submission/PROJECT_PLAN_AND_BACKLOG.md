# Project plan and backlog

## Objective
Deliver a synthetic-data Smart Hospital Platform connecting patient-facing and staff workflows, with independently deployable services, governed AI assistance and end-to-end observability.

## Workstreams and epics

| Epic | User story | Acceptance criteria | Priority |
|---|---|---|---|
| Patient management | As reception, register and find a patient | Unique patient reference; validation; audit record | P0 |
| Appointment | As patient, search and book a doctor slot | Duplicate doctor/slot prevented; conflict returns 409 | P0 |
| Clinical record | As doctor, record and retrieve encounter notes | Role check, access audit, versioned record | P1 |
| Laboratory | As lab staff, create order and record result | Abnormal/critical values routed to human review | P1 |
| Pharmacy | As pharmacist, check stock and medication safety | Source-backed warnings; pharmacist approves/overrides | P1 |
| Bed and ward | As nurse, admit, transfer and discharge | One patient per bed; occupancy updated; events emitted | P1 |
| Billing | As billing officer, generate invoice and claim pre-check | Totals reconcile; missing documents listed | P1 |
| Notification | As patient, receive appointment reminder | Retry, delivery state and duplicate suppression | P2 |
| Agent assistance | As staff, request workflow support | Seven role-scoped agents; no autonomous clinical action | P2 |
| Observability | As on-call, detect and diagnose failures | Traces, metrics, logs, dashboards, alerts and runbook | P0 |
| Cloud delivery | As platform team, deploy repeatably | IaC, ACR, Container Apps, CI/CD and smoke test | P1 |

## Definition of Done
A work item is complete only when implementation is merged, unit/contract tests pass, API/event contract is documented, health/telemetry is present, security review is complete, README/configuration are updated and the acceptance criteria have reproducible evidence.

## Ownership model (adapt names to your team)
| Workstream | Suggested owner |
|---|---|
| Product/backlog and demo | Team lead |
| Domain services and data | Backend lead |
| Frontend and API integration | Frontend lead |
| Azure, containers and CI/CD | Platform lead |
| Agents, MCP/A2A and RAG | AI lead |
| Metrics, dashboards, tests and runbooks | Observability/QA lead |

For an individual submission, one person may own multiple workstreams; update the ownership table to reflect actual work.
