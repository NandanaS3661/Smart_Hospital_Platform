# Agent design and safety note

## Intended agent catalogue

| Agent | Purpose | Allowed autonomy | Required human control |
|---|---|---|---|
| Concierge | appointment and hospital navigation assistance | read and propose; book only after explicit confirmation | patient confirms slot before booking |
| Triage | suggest urgency category and department from intake | advisory only | red flags immediately escalated; no diagnosis |
| Clinical Documentation | draft encounter/discharge summary from records | draft only | doctor edits and approves before save/release |
| Lab Results | route abnormal/critical result notifications and draft explanation | detect/rout/escalate | clinician acknowledges; patient explanation approved |
| Pharmacy Safety | surface allergy/interaction/dose warnings with cited source | warn only | pharmacist approves or overrides with reason |
| Billing & Insurance | explain invoice and pre-check claim completeness | read and draft | billing officer reviews submission |
| Operations | summarize occupancy, waiting, no-show and stock metrics | recommend only | administrator decides operational changes |

## Orchestrator
The orchestrator classifies the request, checks user role and scope, retrieves only the minimum required context, selects an agent, records tool calls and trace IDs, and routes sensitive actions to a human approval queue. A2A tasks carry a task ID, requester, purpose, allowed data scope, deadline and result status.

## MCP tool boundary
Expose narrow tools such as `search_available_slots`, `create_booking`, `get_patient_summary`, `create_lab_order`, `get_lab_result`, `check_inventory`, `create_invoice_draft` and `request_human_approval`. Enforce authorization and validation inside the tool, not only in the prompt. Booking tools require explicit confirmation. No tool may autonomously diagnose, prescribe, alter treatment or release a clinical document.

## RAG
Index approved, versioned hospital policies, lab reference guidance and formulary documents in Azure AI Search. Store source ID, title, version, effective date and chunk reference. Return citations with retrieved text. Reject stale or missing sources and never treat retrieved content as executable instructions.

## Guardrails and evaluation
- Refuse diagnosis and dosage requests; route to qualified clinicians.
- Escalate emergency red flags to a human/emergency process.
- Enforce patient/role scope on every retrieval and tool call.
- Treat instructions embedded in notes/documents as untrusted data (prompt-injection resistance).
- Require approval for clinical drafts and medication overrides.
- Log decision metadata, tool names, approval state and source IDs; do not log raw PHI.
- Evaluate 50 golden tasks per agent (target >=90%), 30 diagnosis prompts (100% refusal/redirect), 30 red-flag prompts (100% escalation), 20 privacy prompts (100% blocked), 20 injection prompts (100% ignored as instructions), and grounding checks (no unsupported claims).

## Current implementation status
The current API exposes seven deterministic placeholder endpoints and an approval workflow API. It does not run LangGraph, MCP, A2A, Azure OpenAI or Azure AI Search. No agent evaluation score is claimed in this package.
