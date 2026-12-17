from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def make_patient():
    return client.post('/api/patients', json={
        'patient_ref': 'PT-T' + str(__import__('time').time_ns())[-8:],
        'full_name': 'Synthetic Test Patient', 'age': 41, 'phone': '0000000000'
    }).json()


def test_approval_requires_pending_and_records_decision():
    created = client.post('/api/approvals', json={
        'request_type': 'clinical_document', 'requested_by': 'doctor-demo',
        'summary': 'Review synthetic discharge summary'
    })
    assert created.status_code == 201
    approval_id = created.json()['id']
    decided = client.post(f'/api/approvals/{approval_id}/decision', json={
        'reviewer': 'consultant-demo', 'decision': 'Approved', 'review_note': 'Reviewed for demo'
    })
    assert decided.status_code == 200
    assert decided.json()['status'] == 'Approved'
    again = client.post(f'/api/approvals/{approval_id}/decision', json={
        'reviewer': 'consultant-demo', 'decision': 'Rejected'
    })
    assert again.status_code == 409


def test_audit_and_outbox_endpoints():
    assert client.get('/api/audit').status_code == 200
    assert client.get('/api/events/outbox').status_code == 200


def test_notification_provider_is_explicitly_mocked():
    body = client.get('/api/notifications').json()
    assert body['provider'] == 'mock'


def test_critical_lab_result_creates_escalation_and_approval():
    patient = make_patient()
    lab = client.post('/api/labs', json={'patient_id': patient['id'], 'test_name': 'Synthetic CBC'})
    assert lab.status_code == 201
    updated = client.patch(f"/api/labs/{lab.json()['id']}", json={
        'status': 'Completed', 'result_summary': 'Synthetic critical flag for training', 'critical': True
    })
    assert updated.status_code == 200 and updated.json()['critical'] is True
    assert any(x['event_type'] == 'CriticalLabValueDetected' for x in client.get('/api/events').json())
    assert any(x['request_type'] == 'critical_lab_result' for x in client.get('/api/approvals').json())


def test_prescription_requires_approval_before_dispensing():
    patient = make_patient()
    med = client.post('/api/pharmacy', json={'name': 'Synthetic Test Medicine ' + str(__import__('time').time_ns())[-6:], 'stock': 2, 'reorder_level': 1})
    assert med.status_code == 201
    prescription = client.post('/api/prescriptions', json={
        'patient_id': patient['id'], 'medicine_name': med.json()['name'],
        'instructions': 'Demo-only; pharmacist to verify', 'prescribed_by': 'doctor-demo'
    })
    assert prescription.status_code == 201
    pid = prescription.json()['id']
    assert client.post(f'/api/prescriptions/{pid}/dispense').status_code == 409
    assert client.post(f'/api/prescriptions/{pid}/approve').status_code == 200
    dispensed = client.post(f'/api/prescriptions/{pid}/dispense')
    assert dispensed.status_code == 200 and dispensed.json()['remaining_stock'] == 1


def test_claim_precheck_lists_missing_documents():
    patient = make_patient()
    invoice = client.post('/api/invoices', json={'patient_id': patient['id'], 'amount': 2500})
    assert invoice.status_code == 201
    result = client.post(f"/api/invoices/{invoice.json()['id']}/claim-precheck", json={'documents': ['invoice']})
    assert result.status_code == 200
    assert set(result.json()['missing_documents']) == {'discharge_summary', 'policy_number'}


def test_checkin_publishes_patient_checked_in_event():
    patient = make_patient()
    appointment = client.post('/api/appointments', json={
        'patient_id': patient['id'], 'doctor_name': 'Dr. Checkin Test',
        'department': 'General Medicine', 'slot': '2099-01-01T' + str(__import__('time').time_ns())[-6:]
    })
    assert appointment.status_code == 201
    checked = client.post(f"/api/appointments/{appointment.json()['id']}/checkin")
    assert checked.status_code == 200 and checked.json()['status'] == 'Checked-in'
    assert any(x['event_type'] == 'PatientCheckedIn' for x in client.get('/api/events').json())


def test_admission_and_discharge_publish_events_and_release_bed():
    from app.db import SessionLocal
    from app.models import Bed
    patient = make_patient()
    db = SessionLocal()
    bed = Bed(ward='Synthetic Ward', bed_code='BED-' + str(__import__('time').time_ns())[-6:], occupied=False)
    db.add(bed); db.commit(); db.refresh(bed); bed_id = bed.id; db.close()
    assigned = client.post(f'/api/beds/{bed_id}/assign', json={'patient_id': patient['id'], 'actor': 'nurse-demo'})
    assert assigned.status_code == 200 and assigned.json()['occupied'] is True
    released = client.post(f'/api/beds/{bed_id}/release?actor=nurse-demo')
    assert released.status_code == 200 and released.json()['occupied'] is False
    assert any(x['event_type'] == 'PatientDischarged' for x in client.get('/api/events').json())


def test_duplicate_doctor_slot_is_rejected_with_409():
    p1, p2 = make_patient(), make_patient()
    slot = '2099-02-01T' + str(__import__('time').time_ns())[-6:]
    body = {'doctor_name': 'Dr. Concurrency Test', 'department': 'General Medicine', 'slot': slot}
    first = client.post('/api/appointments', json={'patient_id': p1['id'], **body})
    second = client.post('/api/appointments', json={'patient_id': p2['id'], **body})
    assert first.status_code == 201
    assert second.status_code == 409


def test_patient_role_cannot_register_other_patient():
    token = client.post('/api/auth/login', json={'username': 'patient', 'password': 'Patient@123'}).json()['access_token']
    response = client.post('/api/patients', headers={'Authorization': f'Bearer {token}'}, json={
        'patient_ref': 'PT-DENY-' + str(__import__('time').time_ns())[-5:],
        'full_name': 'Synthetic Denied Patient', 'age': 30, 'phone': '0000000000'
    })
    assert response.status_code == 403


def test_patient_cannot_read_another_patient_record():
    patient = make_patient()
    token = client.post('/api/auth/login', json={'username': 'patient', 'password': 'Patient@123'}).json()['access_token']
    response = client.get(f"/api/patients/{patient['id']}", headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 403
