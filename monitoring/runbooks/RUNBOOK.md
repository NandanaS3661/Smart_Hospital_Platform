# Operations runbook (template)

## API scrape target down — critical
1. Confirm alert and timestamp in Prometheus/Grafana.
2. Run `docker compose ps` and `docker compose logs --tail=200 backend`.
3. Check `http://localhost:8000/health` and `http://localhost:8000/metrics`.
4. If process is unhealthy, inspect the first application exception and database connectivity.
5. Restore using `docker compose up -d --build backend` after fixing the cause.
6. Confirm Prometheus `up{job="smart-hospital-api"} == 1`, API health is healthy and frontend loads.
7. Record detection, diagnosis and recovery timestamps. Preserve logs without patient details.

## Booking conflict (HTTP 409)
1. Confirm the doctor and slot are identical to an existing booking.
2. Return available alternative slots; do not remove the unique constraint.
3. If conflict rate rises unexpectedly, inspect client retries and booking UX.

## Database unavailable
1. Check `docker compose ps db` and `docker compose logs db`.
2. Check connection string and PostgreSQL readiness.
3. Restore database service and verify `/api/dashboard`.
4. Never delete the database volume as a troubleshooting shortcut.

## Clinical safety incident
1. Stop the affected agent/tool workflow.
2. Escalate to the clinical owner; do not allow an automated clinical action to proceed.
3. Preserve audit metadata and relevant source identifiers, not unnecessary patient text.
4. Review tool permissions, retrieval scope and approval enforcement before re-enabling.

## Incident record template
- Incident ID / severity:
- Start, detected, acknowledged, mitigated, resolved timestamps:
- User impact (synthetic demo only):
- Trigger / alert:
- Timeline:
- Root cause:
- What worked / what failed:
- Corrective and preventive actions (owner, due date):
