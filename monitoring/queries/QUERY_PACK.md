# Monitoring query pack

## Metrics currently emitted by the local demo

| Purpose | PromQL |
|---|---|
| Core API scrape availability | `up{job="smart-hospital-api"}` |
| Microservice scrape availability | `up{job="microservices"}` |
| API request rate | `sum(rate(smart_hospital_api_requests_total[5m]))` |
| API request volume by route | `sum by (route) (smart_hospital_api_requests_total)` |
| Appointments booked | `smart_hospital_appointments_total` |
| Locally dispatched outbox events | `smart_hospital_events_published_total` |
| Agent workflow runs | `sum by (agent,status) (smart_hospital_agent_runs_total)` |
| Critical lab flags | `smart_hospital_critical_lab_alerts_total` |
| Approved prescriptions dispensed | `smart_hospital_prescriptions_dispensed_total` |
| Occupied beds | `smart_hospital_beds_occupied` |
| Pending invoices | `smart_hospital_invoices_pending` |
| Recorded security/audit actions | `sum by (action) (smart_hospital_security_events_total)` |
| API gateway p95 latency | `histogram_quantile(0.95, sum by (le) (rate(hospital_service_request_duration_seconds_bucket{service="api-gateway"}[5m])))` |

The core API metrics are updated by application actions; service runtime counters/histograms are emitted by the independent service containers. The `events_published` counter increments only when an operator marks an outbox record dispatched locally; this is not proof of Service Bus delivery.

## Target-state metrics not yet emitted

| Domain | Metric name | Intended meaning |
|---|---|---|
| Appointment | `sh_appointments_conflicts_total` | rejected duplicate slot attempts |
| Clinical operations | `sh_opd_wait_seconds` | outpatient wait duration |
| Lab | `sh_lab_turnaround_seconds` | lab order to result duration |
| Pharmacy | `sh_pharmacy_stock_low_total` | items below reorder threshold |
| Beds | `sh_beds_occupancy_ratio` | occupied beds / staffed beds |
| Events | `sh_events_dead_lettered_total` | messages dead-lettered |
| Agents | `sh_agent_guardrail_blocks_total` | guardrail blocks |
| Security | `sh_auth_failures_total` | authentication failures |
| Telemetry | OpenTelemetry trace spans | end-to-end trace across gateway, services, DB and events |

Do not expect target-state queries to return data until those metrics are instrumented.
