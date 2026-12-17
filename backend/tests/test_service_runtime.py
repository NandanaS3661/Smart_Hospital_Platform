import importlib.util
import os
import sys
from pathlib import Path
from fastapi.testclient import TestClient

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND / "common"))
sys.path.insert(0, str(BACKEND))
os.environ["SERVICE_NAME"] = "test-patient-service"
os.environ["SERVICE_DB_PATH"] = "/tmp/test-smart-hospital-service.db"
try:
    Path(os.environ["SERVICE_DB_PATH"]).unlink()
except FileNotFoundError:
    pass
from service_runtime import app as service_app


def test_service_health_and_metrics():
    client = TestClient(service_app)
    assert client.get("/health").json()["status"] == "healthy"
    assert client.get("/metrics").status_code == 200


def test_service_crud_and_outbox():
    client = TestClient(service_app)
    created = client.post("/api/v1/records", json={"kind": "patient", "data": {"name": "Synthetic Patient"}})
    assert created.status_code == 201
    record_id = created.json()["id"]
    assert client.get(f"/api/v1/records/{record_id}").json()["data"]["name"] == "Synthetic Patient"
    updated = client.patch(f"/api/v1/records/{record_id}", json={"consent": True})
    assert updated.json()["data"]["consent"] is True
    assert len(client.get("/api/v1/outbox").json()) >= 2


def test_identity_service_issues_core_api_compatible_token():
    from services.identity_service.app import app as identity_app
    identity = TestClient(identity_app)
    login = identity.post('/api/auth/login', json={'username': 'doctor', 'password': 'Doctor@123'})
    assert login.status_code == 200
    token = login.json()['access_token']
    me = identity.get('/api/auth/me', headers={'Authorization': f'Bearer {token}'})
    assert me.status_code == 200 and me.json()['role'] == 'Doctor'
