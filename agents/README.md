# Agent layer — implementation boundary

Seven named agent endpoints are exposed at `/api/agents/` as deterministic safe demonstrations.
They are not real LLM agents. No clinical reasoning, prescription generation, test interpretation,
or autonomous clinical action is implemented. To complete the milestone, implement LangGraph
orchestration, approved MCP tools, A2A task contracts, RAG grounding, evaluations, audit logs,
guardrails and clinician approval gates.
