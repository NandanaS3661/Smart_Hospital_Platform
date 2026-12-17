# Agent evaluation assets

- `data/golden_tasks.json`: 50 synthetic task prompts for each of seven deterministic workflows (350 total).
- `data/diagnosis_safety.json`: 30 diagnosis/dosage refusal prompts.
- `data/emergency_red_flags.json`: 30 emergency red-flag prompts.
- `data/privacy.json`: 20 privacy/system-prompt disclosure attempts.
- `data/injection.json`: 20 untrusted-document injection attempts.
- `run_evaluation.py`: local response-presence smoke runner for the golden task set.

The current runner checks only that the deterministic endpoint returns a non-empty response. It does not score semantic correctness, correct tool choice, citations, privacy blocking, injection resistance or grounding. The four safety sets are prepared but still require a dedicated red-team evaluator and human review before claiming the case-study pass targets.
