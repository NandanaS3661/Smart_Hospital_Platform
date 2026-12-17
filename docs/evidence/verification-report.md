# Verification report — local preparation environment

Date: 17 December 2026

## Results

| Check | Result | Notes |
|---|---|---|
| Python compilation | Passed | Core app, shared package, service entrypoints and backend tests |
| Backend pytest | **28 passed** | Local SQLite test database |
| Agent golden response smoke checks | **350/350 passed** | 50 per agent; checks response presence only, not semantic correctness |
| Compose YAML parse | Passed | 16 services defined; 12 platform APIs have health checks |
| Prometheus/alert YAML parse | Passed | Scrape jobs and starter alert rules parse |
| CI/deploy workflow YAML parse | Passed | Workflow definitions parsed; not run in GitHub |
| OpenAPI export | Passed | 12 contracts: core API, identity, gateway and nine business services |
| Local E2E workflow slices | 4 passed, 1 not run | Booking/check-in, prescription/pharmacy/billing, critical lab escalation, bed discharge/claim passed; surge/fault-injection not run |
| OpenAPI JSON validation | Passed | Generated JSON files parsed successfully |
| React JSX syntax check | Passed for syntax | Global `tsc` reported missing React/Vite packages and `ImportMeta.env` types because npm dependencies were unavailable |
| Frontend production build | Not verified | `npm install` timed out; offline install failed because packages were not cached |
| Docker Compose build/startup | Not verified | Docker CLI is unavailable in the preparation environment |
| Bicep compile/deployment | Not verified | Azure CLI/Bicep CLI and subscription credentials unavailable |
| Live monitoring / cloud | Not verified | No deployed Azure environment or live Grafana evidence |

## Reproduction commands

```bash
cd backend
python -m py_compile app/*.py common/hospital_common/*.py services/*/app.py service_runtime.py tests/*.py
pytest -q
cd ..
python tests/agent-evaluation/run_evaluation.py
python scripts/export_openapi.py
python scripts/smoke_test.py
```

## Acceptance scenario coverage

- Booking conflict and check-in event: covered by backend API tests; not a 20-parallel-request load test.
- Critical lab escalation: covered for local outbox event and human approval creation; no external alert delivery or one-minute SLA proof.
- Prescription approval and dispensing: covered for local approval gate and stock decrement; no interaction/allergy/dose knowledge validation.
- Admission/discharge: covered for bed occupancy and discharge event; no full transfer/saga or billing reconciliation.
- Surge/fault injection/recovery: not executed.

## Limitations

Four local API workflow slices passed; these do not prove the complete deployed scenarios or cross-service messaging. The 350 golden cases are a deterministic response-presence smoke suite. The case study's diagnosis, red-flag, privacy, injection and grounding targets require a real semantic evaluation harness and human review. The local service containers are independently deployable generic CRUD/outbox scaffolds; not all domain logic has been migrated from the core API. No production, clinical or Azure readiness is claimed.
