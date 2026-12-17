from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json()["status"] == "healthy"

def test_dashboard():
    response = client.get("/api/dashboard")
    assert response.status_code == 200
    assert "appointments" in response.json()

def test_agent_catalogue():
    response = client.get("/api/agents/")
    assert response.status_code == 200
    assert len(response.json()) == 7


def test_prometheus_metrics_include_business_counters():
    response = client.get('/metrics')
    assert response.status_code == 200
    assert 'smart_hospital_appointments_total' in response.text
    assert 'smart_hospital_agent_runs_total' in response.text
