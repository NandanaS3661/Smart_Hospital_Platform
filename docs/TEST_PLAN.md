# Test plan

Minimum tests to add and execute:
- Health endpoint returns healthy.
- Patient reference uniqueness is enforced.
- Booking concurrency test: for 20 simultaneous requests for one doctor/slot, exactly one
  booking succeeds and the remainder receive conflict responses.
- A user cannot read another patient's records (403) after authentication is implemented.
- Lab critical-result event reaches the doctor workflow and is acknowledged within the target SLO.
- Malformed event is dead-lettered without stopping other consumers.
- Allergy/interaction warning blocks unsafe dispense pending pharmacist review.
- Discharge with missing claim documents returns the missing-document list.
- Telemetry search does not reveal synthetic patient names or identifiers.
- Clean-environment deployment and smoke tests succeed.

Do not mark tests passed until they have actually been run.
