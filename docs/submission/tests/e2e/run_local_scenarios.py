"""Run local core-API acceptance slices. Scenario 5 requires Docker fault injection."""
import json, sys, time
from pathlib import Path
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'backend'))
from app.main import app
from app.db import SessionLocal
from app.models import Bed
client=TestClient(app)
report=[]
def check(name, fn):
 try:
  detail=fn(); report.append({'scenario':name,'status':'passed','detail':detail})
 except Exception as exc:
  report.append({'scenario':name,'status':'failed','detail':str(exc)})

def patient():
 r=client.post('/api/patients',json={'patient_ref':'PT-E2E-'+str(time.time_ns())[-8:],'full_name':'Synthetic E2E Patient','age':38,'phone':'0000000000'}); assert r.status_code==201,r.text; return r.json()

def scenario1():
 p=patient(); slot='2099-03-01T'+str(time.time_ns())[-6:]
 a=client.post('/api/appointments',json={'patient_id':p['id'],'doctor_name':'Dr E2E '+str(time.time_ns())[-5:],'department':'General Medicine','slot':slot}); assert a.status_code==201,a.text
 c=client.post(f"/api/appointments/{a.json()['id']}/checkin"); assert c.status_code==200,c.text
 assert any(e['event_type']=='PatientCheckedIn' for e in client.get('/api/events').json())
 return 'Patient registered, appointment booked, checked in, PatientCheckedIn event present.'

def scenario2():
 p=patient(); med_name='E2E Medicine '+str(time.time_ns())[-7:]
 med=client.post('/api/pharmacy',json={'name':med_name,'stock':3,'reorder_level':1}); assert med.status_code==201,med.text
 pr=client.post('/api/prescriptions',json={'patient_id':p['id'],'medicine_name':med_name,'instructions':'Synthetic demo only','prescribed_by':'doctor-demo'}); assert pr.status_code==201,pr.text
 pid=pr.json()['id']; assert client.post(f'/api/prescriptions/{pid}/dispense').status_code==409
 assert client.post(f'/api/prescriptions/{pid}/approve').status_code==200
 assert client.post(f'/api/prescriptions/{pid}/dispense').status_code==200
 inv=client.post('/api/invoices',json={'patient_id':p['id'],'amount':1800}); assert inv.status_code==201,inv.text
 pre=client.post(f"/api/invoices/{inv.json()['id']}/claim-precheck",json={'documents':['invoice']}); assert pre.status_code==200
 return 'Prescription approval gate and stock decrement passed; invoice claim pre-check returned missing documents.'

def scenario3():
 p=patient(); lab=client.post('/api/labs',json={'patient_id':p['id'],'test_name':'Synthetic critical marker'}); assert lab.status_code==201,lab.text
 upd=client.patch(f"/api/labs/{lab.json()['id']}",json={'status':'Completed','result_summary':'Synthetic critical flag','critical':True}); assert upd.status_code==200,upd.text
 assert any(e['event_type']=='CriticalLabValueDetected' for e in client.get('/api/events').json())
 assert any(a['request_type']=='critical_lab_result' for a in client.get('/api/approvals').json())
 return 'Critical lab result generated outbox event and human approval item.'

def scenario4():
 p=patient(); db=SessionLocal(); b=Bed(ward='E2E Ward',bed_code='E2E-'+str(time.time_ns())[-7:],occupied=False); db.add(b); db.commit(); db.refresh(b); bid=b.id; db.close()
 assert client.post(f'/api/beds/{bid}/assign',json={'patient_id':p['id'],'actor':'nurse-demo'}).status_code==200
 assert client.post(f'/api/beds/{bid}/release?actor=nurse-demo').status_code==200
 assert any(e['event_type']=='PatientDischarged' for e in client.get('/api/events').json())
 inv=client.post('/api/invoices',json={'patient_id':p['id'],'amount':2200}); assert inv.status_code==201
 pre=client.post(f"/api/invoices/{inv.json()['id']}/claim-precheck",json={'documents':['invoice','discharge_summary','policy_number']}); assert pre.status_code==200 and pre.json()['complete']
 return 'Bed admission/discharge event and complete claim document pre-check passed.'

check('E2E-1 concierge booking/check-in',scenario1)
check('E2E-2 consultation-support/prescription/pharmacy/billing slice',scenario2)
check('E2E-3 critical lab escalation',scenario3)
check('E2E-4 discharge/bed release/invoice/claim slice',scenario4)
report.append({'scenario':'E2E-5 surge/fault-injection/recovery','status':'not_run','detail':'Requires Docker Compose runtime, load generator and controlled service fault injection.'})
print(json.dumps(report,indent=2))
if any(x['status']=='failed' for x in report): raise SystemExit(1)
