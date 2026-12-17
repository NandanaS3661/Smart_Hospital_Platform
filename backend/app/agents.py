from fastapi import APIRouter
from pydantic import BaseModel, Field
from .workflows import AGENTS

router = APIRouter(prefix="/api/agents", tags=["Hospital Agents"])

class AgentRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    context: dict = {}

@router.get("/")
def list_agents():
    return [{"id":k,"name":v[0],"purpose":v[1],"mode":"deterministic-workflow","human_review_required":True} for k,v in AGENTS.items()]

@router.post("/{agent_name}")
def run_agent_legacy(agent_name: str, payload: AgentRequest):
    return {"agent":agent_name,"status":"workflow-available","response":"Use POST /api/agents/{agent_name}/run for the governed workflow endpoint.","input_received":True,"human_review_required":True,"tools_called":[]}
