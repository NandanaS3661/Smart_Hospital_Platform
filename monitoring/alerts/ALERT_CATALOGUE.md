# Alert catalogue

| Alert | Target condition | Severity | Response |
|---|---|---|---|
| API target down | `up{job="smart-hospital-api"} == 0` for 2m | Sev1 | API-down runbook |
| API error rate | 5xx ratio >5% for 5m | Sev2 | inspect backend logs and dependencies |
| Booking latency | booking p95 >800ms for 10m | Sev3 | inspect DB/query and dependency latency |
| Event DLQ | >5 messages / 10m or oldest >15m | Sev2 | inspect poison event and consumer; replay only after fix |
| Critical lab acknowledgement | unacknowledged >1m | Sev1 | page clinical lead; follow clinical escalation policy |
| Container restarts | >3 restarts / 15m | Sev2 | inspect crash logs and resource limits |
| Database saturation | CPU >85% or connections >80% for 10m | Sev3 | inspect query load and connection pooling |
| LLM throttling | 429 ratio >10% for 10m | Sev3 | backoff, concurrency limit and safe deterministic fallback |
| Guardrail spike | >3x baseline | Sev3 | inspect attack pattern and policy changes |
| Forbidden access | >10 attempts / 5m | Sev2 | inspect identity and audit trail |

Only the API target-down rule is currently configured as a working Prometheus alert. Other rows are target-state specifications and require the corresponding metrics/data sources and alert wiring.
