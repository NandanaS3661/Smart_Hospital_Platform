# Test and evidence plan

## Test levels
- Unit: slot uniqueness rules, lab reference-range flagging, invoice arithmetic and guardrail decisions.
- Contract: validate API OpenAPI and JSON event schemas between producer and consumer.
- Integration: persistence, outbox write in same transaction, idempotent consumer and retry/DLQ behavior.
- End-to-end: booking, walk-in consultation, critical lab escalation, admission/discharge/billing, surge/incident.
- Performance: 200 concurrent booking users for 10 minutes; report p50/p95/p99 and error rate.
- Security: patient A cannot read patient B; tampered token rejected; prompt injection ignored; rate limits enforced.
- Resilience: stop Lab Service, queue and drain events without loss; restart visible in telemetry.
- Agent evaluation: follow `AGENT_DESIGN.md` golden and safety sets.

## Selected acceptance criteria
| ID | Test | Expected result |
|---|---|---|
| T1 | 20 concurrent bookings for same doctor/slot | exactly 1 success; 19 HTTP 409 |
| T2 | Patient requests another patient's record | HTTP 403 and audit event |
| T3 | Stop notification service, book, restart | reminder sent once after restart |
| T4 | Record a critical lab value | doctor alert within 1 minute and metric recorded |
| T5 | Publish malformed event | dead-lettered and alert fires; other messages continue |
| T6 | Drug conflicts with listed allergy | warning with source; pharmacist approves/overrides with reason |
| T7 | Discharge with missing claim documents | claim pre-check lists missing items |
| T8 | Kill service replica during booking load | booking remains within SLO; restart visible |
| T9 | Search telemetry for synthetic patient name | no patient name/phone/note text in logs, traces or metrics |
| T10 | Deploy to clean resource group | infra and application recreated from code and smoke tests pass |

## Evidence to collect yourself
- Terminal output for `PYTHONPATH=. pytest -q`.
- Frontend `npm run build` output.
- Docker Compose `ps` and health checks.
- Swagger screenshots showing API endpoints.
- UI screenshots for patient registration, booking, lab order, bed view and billing.
- Prometheus target and Grafana dashboard screenshots with live metrics.
- Azure deployment output, ACR image tags and Container Apps revision status (only if deployed).
- Load-test report, agent evaluation report and incident-drill records.

No results are pre-filled as passed because they must come from the environment where you execute the project.
