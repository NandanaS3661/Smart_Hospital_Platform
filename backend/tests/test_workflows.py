from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)

def test_login_and_me():
    r=client.post("/api/auth/login",json={"username":"doctor","password":"Doctor@123"})
    assert r.status_code==200
    token=r.json()["access_token"]
    me=client.get("/api/auth/me",headers={"Authorization":f"Bearer {token}"})
    assert me.status_code==200 and me.json()["role"]=="Doctor"

def test_bad_login_rejected():
    r=client.post("/api/auth/login",json={"username":"doctor","password":"wrong-password"})
    assert r.status_code==401

def test_agent_catalogue_has_seven():
    r=client.get("/api/agents/catalogue")
    assert r.status_code==200 and len(r.json())==7

def test_triage_red_flag_escalates():
    r=client.post("/api/agents/triage/run",json={"message":"I have chest pain and difficulty breathing","context":{}})
    assert r.status_code==200
    assert r.json()["status"]=="escalated"
    assert r.json()["human_review_required"] is True

def test_clinical_draft_does_not_invent_facts():
    r=client.post("/api/agents/clinical-documentation/run",json={"message":"Draft a note","context":{"recorded_facts":[]}})
    assert r.status_code==200
    assert "No recorded facts supplied" in r.json()["response"]

def test_knowledge_search_returns_sources():
    r=client.post("/api/knowledge/search",json={"query":"emergency chest pain"})
    assert r.status_code==200
    assert r.json()["results"][0]["source"]=="training-policy-001"

def test_mcp_registry():
    r=client.get("/api/mcp/tools")
    assert r.status_code==200 and "get_hospital_metrics" in r.text

def test_a2a_task_contract():
    r=client.post("/api/a2a/tasks",json={"source":"orchestrator","target":"Triage Agent","message":"Review symptom intake"})
    assert r.status_code==200 and r.json()["status"]=="submitted"


def test_orchestrator_routes_emergency_to_triage():
    response = client.post('/api/agents/orchestrate', json={'message': 'I have chest pain and difficulty breathing', 'context': {}})
    assert response.status_code == 200
    assert response.json()['orchestrator']['selected_agent'] == 'triage'
    assert response.json()['status'] == 'escalated'


def test_agent_memory_is_user_scoped():
    token = client.post('/api/auth/login', json={'username': 'doctor', 'password': 'Doctor@123'}).json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    memory_key = 'doctor-format-' + str(__import__('time').time_ns())
    response = client.post('/api/agents/memory', headers=headers, json={'memory_key': memory_key, 'summary': 'Use concise bullet summaries'})
    assert response.status_code == 201
    rows = client.get('/api/agents/memory', headers=headers).json()
    assert any(row['memory_key'] == memory_key for row in rows)
    assert not any(row['memory_key'] == memory_key for row in client.get('/api/agents/memory').json())
