# 12–15 minute local demo script

1. Explain CityCare's fictional 300-bed hospital scenario and the use of synthetic data only.
2. Start with Overview and explain patient, appointment, lab, occupied bed, low-stock and pending invoice counts.
3. Open Patients and register a fictional patient. Show the record in the directory.
4. Open Appointments and book a slot. Repeat the same doctor/slot to demonstrate HTTP 409 conflict protection in Swagger.
5. Create a lab order and show it in Laboratory. Explain that clinical interpretation is not automated.
6. Show Pharmacy stock and Wards & Beds. Explain admission assignment and release APIs through Swagger.
7. Create an approval request, decide it once and show that a second decision is rejected.
8. Open `/api/audit` and `/api/events/outbox` to explain audit entries and the local outbox. Be clear that Service Bus relay is not included.
9. Show `/api/agents/` and explain that agents are deterministic safe placeholders, not live LLM agents.
10. Show Prometheus metrics and the six Grafana template dashboards. Explain only API request metrics are currently instrumented.
11. Close with implemented capabilities and remaining engineering items from `IMPLEMENTATION_STATUS.md`.
