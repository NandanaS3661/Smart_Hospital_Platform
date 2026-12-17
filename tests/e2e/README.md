# End-to-end scenario runner

Run the local core-API acceptance slices:

```bash
python tests/e2e/run_local_scenarios.py
```

The runner exercises booking/check-in, prescription approval and dispensing, critical lab escalation, and bed discharge/invoice claim pre-check. Scenario 5 (surge/fault injection/recovery) is deliberately marked not run because it requires a working Docker Compose environment and controlled load/fault injection. These local API slices do not prove the complete deployed case-study scenarios.
