"""Governed local MCP-style tool registry and A2A task handoff contract.
This is an HTTP training implementation, not a hosted MCP/A2A production transport.
"""
from datetime import datetime, timezone
TOOLS = {
 "search_appointments":{"description":"List appointment records for scheduling support","input_schema":{"type":"object","properties":{},"additionalProperties":False},"required_role":["Admin","Receptionist","Doctor","Patient"]},
 "get_hospital_metrics":{"description":"Read synthetic operational aggregate counts","input_schema":{"type":"object","properties":{},"additionalProperties":False},"required_role":["Admin","Doctor","Nurse"]},
 "search_knowledge_base":{"description":"Retrieve approved training policy snippets","input_schema":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"],"additionalProperties":False},"required_role":["Admin","Doctor","Nurse","Pharmacist","Billing"]}
}
def task(task_id, source, target, message, status="submitted"):
    return {"id":task_id,"source":source,"target":target,"message":message,"status":status,"created_at":datetime.now(timezone.utc).isoformat()}
