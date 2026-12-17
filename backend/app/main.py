import os, json
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select, func, inspect, text
from sqlalchemy.exc import IntegrityError
from prometheus_client import Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response
from .db import Base, engine, get_db
from .models import Patient, Appointment, LabOrder, Medicine, Bed, Invoice, Approval, AuditEntry, OutboxEvent, AgentMemory, Prescription
from .agents import router as agents_router
from .security import DEMO_USERS, issue_token, current_user, require_roles
from .workflows import run_workflow, AGENTS, retrieve_knowledge
from pydantic import BaseModel, Field
from .schemas import PatientCreate, AppointmentCreate, LabCreate, LabUpdate, MedicineCreate, InvoiceCreate, ApprovalCreate, ApprovalDecision, BedAssignment, AuditCreate, PrescriptionCreate

Base.metadata.create_all(bind=engine)
# Lightweight forward migration for existing local demo databases.
try:
    with engine.begin() as connection:
        if "critical" not in {c["name"] for c in inspect(engine).get_columns("lab_orders")}:
            connection.execute(text("ALTER TABLE lab_orders ADD COLUMN critical BOOLEAN NOT NULL DEFAULT FALSE"))
        if "patient_id" not in {c["name"] for c in inspect(engine).get_columns("beds")}:
            connection.execute(text("ALTER TABLE beds ADD COLUMN patient_id INTEGER NULL"))
except Exception:
    pass
app = FastAPI(title="Smart Hospital Platform API", version="0.1.0",
              description="Smart Hospital training platform using synthetic data only. Not for clinical use.")
origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://localhost:5174"
).split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
REQUESTS = Counter("smart_hospital_api_requests_total", "API requests", ["route"])
APPOINTMENTS_BOOKED = Counter("smart_hospital_appointments_total", "Appointments booked")
EVENTS_PUBLISHED = Counter("smart_hospital_events_published_total", "Outbox events marked as published")
AGENT_RUNS = Counter("smart_hospital_agent_runs_total", "Deterministic agent workflow runs", ["agent", "status"])
CRITICAL_LAB_ALERTS = Counter("smart_hospital_critical_lab_alerts_total", "Critical lab flags raised")
PRESCRIPTIONS_DISPENSED = Counter("smart_hospital_prescriptions_dispensed_total", "Prescriptions dispensed after approval")
SECURITY_EVENTS = Counter("smart_hospital_security_events_total", "Security and audit events", ["action"])
BEDS_OCCUPIED = Gauge("smart_hospital_beds_occupied", "Currently occupied beds")
INVOICES_PENDING = Gauge("smart_hospital_invoices_pending", "Currently pending invoices")

@app.middleware("http")
async def count_requests(request, call_next):
    response = await call_next(request)
    REQUESTS.labels(route=getattr(request.scope.get("route"), "path", "unmatched")).inc()
    return response



class LoginRequest(BaseModel):
    username: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=8, max_length=200)

class AgentWorkflowRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    context: dict = {}

class KnowledgeQuery(BaseModel):
    query: str = Field(min_length=2, max_length=500)

def own_patient_id(db: Session, user: dict):
    # Training account mapping: the synthetic `patient` login is linked to PT-10001.
    patient = db.scalar(select(Patient).where(Patient.patient_ref == "PT-10001"))
    return patient.id if patient else None

@app.post("/api/auth/login")
def login(payload: LoginRequest):
    user = DEMO_USERS.get(payload.username)
    if not user or not __import__("hmac").compare_digest(user["password"], payload.password):
        raise HTTPException(401, "Invalid username or password")
    return {"access_token": issue_token(payload.username, user["role"]), "token_type":"bearer",
            "expires_in": __import__("os").getenv("TOKEN_TTL_SECONDS","3600"), "role":user["role"]}

@app.get("/api/auth/me")
def who_am_i(user=Depends(current_user)):
    return {"username":user["sub"],"role":user["role"]}

@app.get("/api/agents/")
def list_agents_legacy():
    return [{"id": k, "name": v[0], "purpose": v[1], "mode": "deterministic-workflow", "human_review_required": True} for k, v in AGENTS.items()]

@app.get("/api/agents/catalogue")
def agent_catalogue():
    return [{"id":k,"name":v[0],"purpose":v[1],"autonomy":"assist-only","human_approval":True} for k,v in AGENTS.items()]

@app.post("/api/agents/{agent_name}/run")
def execute_agent(agent_name: str, payload: AgentWorkflowRequest, db: Session=Depends(get_db), user=Depends(current_user)):
    result=run_workflow(agent_name,payload.message,payload.context,db)
    AGENT_RUNS.labels(agent_name, str(result.get("status", "completed"))).inc()
    db.add(AuditEntry(actor=user["sub"],action="agent.run",resource_type="agent",resource_id=agent_name))
    db.commit()
    return result


class MemoryWrite(BaseModel):
    memory_key: str = Field(min_length=1, max_length=120)
    summary: str = Field(min_length=1, max_length=2000)

@app.get("/api/agents/memory")
def list_agent_memory(db: Session = Depends(get_db), user=Depends(current_user)):
    rows = db.scalars(select(AgentMemory).where(AgentMemory.owner == user["sub"]).order_by(AgentMemory.updated_at.desc())).all()
    return [{"id": x.id, "memory_key": x.memory_key, "summary": x.summary, "updated_at": x.updated_at} for x in rows]

@app.post("/api/agents/memory", status_code=201)
def save_agent_memory(payload: MemoryWrite, db: Session = Depends(get_db), user=Depends(current_user)):
    item = db.scalar(select(AgentMemory).where(AgentMemory.owner == user["sub"], AgentMemory.memory_key == payload.memory_key))
    if item:
        item.summary = payload.summary
        item.updated_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
    else:
        item = AgentMemory(owner=user["sub"], memory_key=payload.memory_key, summary=payload.summary)
        db.add(item)
    db.add(AuditEntry(actor=user["sub"], action="agent.memory.updated", resource_type="agent_memory", resource_id=payload.memory_key))
    db.commit(); db.refresh(item)
    return {"id": item.id, "memory_key": item.memory_key, "summary": item.summary, "status": "saved"}

@app.post("/api/agents/orchestrate")
def orchestrate_agent(payload: AgentWorkflowRequest, db: Session = Depends(get_db), user=Depends(current_user)):
    text = payload.message.lower()
    if any(x in text for x in ("chest pain", "difficulty breathing", "unconscious", "severe bleeding", "stroke")):
        selected = "triage"
    elif any(x in text for x in ("appointment", "book", "reschedule")):
        selected = "concierge"
    elif any(x in text for x in ("lab", "result", "test report")):
        selected = "lab-results"
    elif any(x in text for x in ("medicine", "medication", "prescription", "allergy")):
        selected = "pharmacy-safety"
    elif any(x in text for x in ("invoice", "claim", "billing")):
        selected = "billing-insurance"
    elif any(x in text for x in ("summary", "discharge", "encounter", "consultation")):
        selected = "clinical-documentation"
    else:
        selected = "operations"
    result = run_workflow(selected, payload.message, payload.context, db)
    AGENT_RUNS.labels(selected, str(result.get("status", "completed"))).inc()
    result["orchestrator"] = {"strategy": "deterministic-intent-router", "selected_agent": selected}
    db.add(AuditEntry(actor=user["sub"], action="agent.orchestrated", resource_type="agent", resource_id=selected))
    db.commit()
    return result

@app.post("/api/knowledge/search")
def knowledge_search(payload: KnowledgeQuery, user=Depends(current_user)):
    docs=json.load(open(os.path.join(os.path.dirname(__file__),"knowledge_base.json"),encoding="utf-8"))
    return {"query":payload.query,"results":retrieve_knowledge(payload.query,docs),"grounding":"local synthetic training knowledge base"}

@app.get("/api/events")
def list_events(db: Session=Depends(get_db), user=Depends(require_roles("Admin", "SRE", "Doctor", "Nurse", "Lab", "Receptionist", "Billing"))):
    return db.scalars(select(OutboxEvent).order_by(OutboxEvent.id.desc()).limit(200)).all()

@app.post("/api/events/{event_id}/dispatch")
def dispatch_event(event_id:int,db:Session=Depends(get_db),user=Depends(require_roles("Admin"))):
    event=db.get(OutboxEvent,event_id)
    if not event: raise HTTPException(404,"Event not found")
    if event.status=="Published": raise HTTPException(409,"Event already dispatched")
    event.status="Published"
    EVENTS_PUBLISHED.inc()
    SECURITY_EVENTS.labels("event.dispatched").inc()
    db.add(AuditEntry(actor=user["sub"],action="event.dispatched",resource_type="outbox_event",resource_id=str(event.id)))
    db.commit()
    return {"event_id":event.id,"status":event.status,"note":"Marked as dispatched in local demo. Configure Azure Service Bus relay for external delivery."}

@app.get("/health")
def health():
    return {"status": "healthy", "environment": os.getenv("APP_ENV", "local")}

@app.get("/metrics")
def metrics(db: Session = Depends(get_db)):
    BEDS_OCCUPIED.set(db.scalar(select(func.count()).select_from(Bed).where(Bed.occupied == True)) or 0)
    INVOICES_PENDING.set(db.scalar(select(func.count()).select_from(Invoice).where(Invoice.status == "Pending")) or 0)
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db), user=Depends(current_user)):
    return {
        "patients": db.scalar(select(func.count()).select_from(Patient)) or 0,
        "appointments": db.scalar(select(func.count()).select_from(Appointment)) or 0,
        "lab_orders": db.scalar(select(func.count()).select_from(LabOrder)) or 0,
        "occupied_beds": db.scalar(select(func.count()).select_from(Bed).where(Bed.occupied == True)) or 0,
        "low_stock": db.scalar(select(func.count()).select_from(Medicine).where(Medicine.stock <= Medicine.reorder_level)) or 0,
        "pending_invoices": db.scalar(select(func.count()).select_from(Invoice).where(Invoice.status == "Pending")) or 0,
        "critical_lab_orders": db.scalar(select(func.count()).select_from(LabOrder).where(LabOrder.critical.is_(True))) or 0
    }

@app.get("/api/patients")
def list_patients(db: Session = Depends(get_db), user=Depends(current_user)):
    query = select(Patient).order_by(Patient.id.desc())
    if user["role"] == "Patient":
        patient_id = own_patient_id(db, user)
        return [db.get(Patient, patient_id)] if patient_id else []
    if user["role"] not in ("Admin", "Receptionist", "Doctor", "Nurse", "Lab", "Pharmacist", "Billing", "SRE"):
        raise HTTPException(403, "Role cannot list patient records")
    return db.scalars(query).all()

@app.post("/api/patients", status_code=201)
def create_patient(payload: PatientCreate, db: Session = Depends(get_db), user=Depends(require_roles("Receptionist","Doctor","Nurse"))):
    if db.scalar(select(Patient).where(Patient.patient_ref == payload.patient_ref)):
        raise HTTPException(409, "Patient reference already exists")
    obj = Patient(**payload.model_dump())
    db.add(obj); db.flush()
    db.add(OutboxEvent(event_type="PatientRegistered", aggregate_id=str(obj.id), payload_json=json.dumps({"patient_id":obj.id,"patient_ref":obj.patient_ref})))
    db.add(AuditEntry(actor=user["sub"], action="patient.registered", resource_type="patient", resource_id=str(obj.id)))
    db.commit(); db.refresh(obj)
    return obj

@app.get("/api/patients/{patient_id}")
def get_patient(patient_id:int, db:Session=Depends(get_db), user=Depends(current_user)):
    item=db.get(Patient,patient_id)
    if not item: raise HTTPException(404,"Patient not found")
    if user["role"] == "Patient" and own_patient_id(db, user) != item.id:
        raise HTTPException(403, "Patient account cannot access another patient record")
    if user["role"] not in ("Admin", "Patient", "Receptionist", "Doctor", "Nurse", "Lab", "Billing", "SRE"):
        raise HTTPException(403, "Role cannot read patient records")
    db.add(AuditEntry(actor=user["sub"],action="patient.read",resource_type="patient",resource_id=str(item.id))); db.commit()
    return item

@app.patch("/api/patients/{patient_id}")
def update_patient(patient_id:int, payload:dict, db:Session=Depends(get_db), user=Depends(require_roles("Patient","Receptionist","Admin"))):
    item=db.get(Patient,patient_id)
    if not item: raise HTTPException(404,"Patient not found")
    if user["role"] == "Patient" and own_patient_id(db, user) != item.id:
        raise HTTPException(403, "Patient account can only update its linked synthetic record")
    for field in ("full_name","age","phone"):
        if field in payload: setattr(item,field,payload[field])
    SECURITY_EVENTS.labels("patient.updated").inc()
    db.add(AuditEntry(actor=user["sub"],action="patient.updated",resource_type="patient",resource_id=str(item.id))); db.commit(); db.refresh(item); return item

@app.get("/api/appointments")
def list_appointments(db: Session = Depends(get_db), user=Depends(current_user)):
    query = select(Appointment).order_by(Appointment.id.desc())
    if user["role"] == "Patient":
        patient_id = own_patient_id(db, user)
        return db.scalars(query.where(Appointment.patient_id == patient_id)).all() if patient_id else []
    if user["role"] not in ("Admin", "Receptionist", "Doctor", "Nurse", "Lab", "Billing", "SRE"):
        raise HTTPException(403, "Role cannot list appointments")
    return db.scalars(query).all()

@app.post("/api/appointments", status_code=201)
def create_appointment(payload: AppointmentCreate, db: Session = Depends(get_db), user=Depends(require_roles("Receptionist","Patient","Doctor"))):
    if not db.get(Patient, payload.patient_id):
        raise HTTPException(404, "Patient not found")
    if user["role"] == "Patient" and own_patient_id(db, user) != payload.patient_id:
        raise HTTPException(403, "Patient account can only book for its linked synthetic record")
    obj = Appointment(**payload.model_dump())
    try:
        db.add(obj)
        db.flush()
        db.add(OutboxEvent(event_type="AppointmentBooked", aggregate_id=str(obj.id), payload_json=json.dumps({"appointment_id": obj.id, "patient_id": obj.patient_id, "doctor_name": obj.doctor_name, "slot": obj.slot})))
        db.commit()
        APPOINTMENTS_BOOKED.inc()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This doctor already has a booking for that slot")
    db.refresh(obj)
    return obj


@app.patch("/api/appointments/{appointment_id}")
def update_appointment(appointment_id: int, payload: dict, db: Session = Depends(get_db), user=Depends(require_roles("Receptionist","Doctor","Admin"))):
    item=db.get(Appointment, appointment_id)
    if not item: raise HTTPException(404,"Appointment not found")
    status=str(payload.get("status",item.status))
    if status not in ("Booked","Confirmed","Completed","Cancelled","No-show","Checked-in"): raise HTTPException(422,"Invalid appointment status")
    if payload.get("slot") and payload["slot"] != item.slot: item.slot=str(payload["slot"])
    item.status=status
    db.add(AuditEntry(actor=user["sub"],action="appointment."+status.lower(),resource_type="appointment",resource_id=str(item.id)))
    try: db.commit()
    except IntegrityError: db.rollback(); raise HTTPException(409,"Requested slot is already booked for this doctor")
    db.refresh(item); return item

@app.post("/api/appointments/{appointment_id}/checkin")
def checkin_appointment(appointment_id:int, db:Session=Depends(get_db), user=Depends(require_roles("Receptionist","Nurse","Admin"))):
    item=db.get(Appointment,appointment_id)
    if not item: raise HTTPException(404,"Appointment not found")
    if item.status not in ("Booked","Confirmed"): raise HTTPException(409,"Appointment cannot be checked in from its current status")
    item.status="Checked-in"
    db.add(OutboxEvent(event_type="PatientCheckedIn",aggregate_id=str(item.patient_id),payload_json=json.dumps({"appointment_id":item.id,"patient_id":item.patient_id})))
    db.add(AuditEntry(actor=user["sub"],action="appointment.checked_in",resource_type="appointment",resource_id=str(item.id)))
    db.commit(); db.refresh(item); return item

@app.patch("/api/pharmacy/{medicine_id}")
def update_medicine(medicine_id: int, payload: dict, db: Session = Depends(get_db), user=Depends(require_roles("Pharmacist","Admin"))):
    item=db.get(Medicine,medicine_id)
    if not item: raise HTTPException(404,"Medicine not found")
    if "stock" in payload:
        stock=int(payload["stock"])
        if stock < 0: raise HTTPException(422,"Stock cannot be negative")
        item.stock=stock
    if "reorder_level" in payload:
        level=int(payload["reorder_level"])
        if level < 0: raise HTTPException(422,"Reorder level cannot be negative")
        item.reorder_level=level
    db.add(AuditEntry(actor=user["sub"],action="pharmacy.inventory_updated",resource_type="medicine",resource_id=str(item.id)))
    db.commit(); db.refresh(item); return item

@app.patch("/api/invoices/{invoice_id}")
def update_invoice(invoice_id: int, payload: dict, db: Session = Depends(get_db), user=Depends(require_roles("Billing","Admin"))):
    item=db.get(Invoice,invoice_id)
    if not item: raise HTTPException(404,"Invoice not found")
    status=str(payload.get("status",item.status))
    if status not in ("Pending","Paid","Rejected","Submitted"): raise HTTPException(422,"Invalid invoice status")
    item.status=status
    db.add(AuditEntry(actor=user["sub"],action="invoice."+status.lower(),resource_type="invoice",resource_id=str(item.id)))
    db.commit(); db.refresh(item); return item

@app.get("/api/labs")
def list_labs(db: Session = Depends(get_db), user=Depends(current_user)):
    query = select(LabOrder).order_by(LabOrder.id.desc())
    if user["role"] == "Patient":
        patient_id = own_patient_id(db, user)
        return db.scalars(query.where(LabOrder.patient_id == patient_id)).all() if patient_id else []
    if user["role"] not in ("Admin", "Doctor", "Nurse", "Lab", "Billing", "SRE"):
        raise HTTPException(403, "Role cannot list lab orders")
    return db.scalars(query).all()

@app.post("/api/labs", status_code=201)
def create_lab(payload: LabCreate, db: Session = Depends(get_db), user=Depends(require_roles("Lab","Doctor"))):
    if not db.get(Patient, payload.patient_id):
        raise HTTPException(404, "Patient not found")
    obj = LabOrder(**payload.model_dump()); db.add(obj); db.flush()
    db.add(OutboxEvent(event_type="LabOrdered",aggregate_id=str(obj.patient_id),payload_json=json.dumps({"lab_order_id":obj.id,"patient_id":obj.patient_id,"test_name":obj.test_name})))
    db.add(AuditEntry(actor=user["sub"],action="lab.ordered",resource_type="lab_order",resource_id=str(obj.id)))
    db.commit(); db.refresh(obj); return obj

@app.patch("/api/labs/{lab_id}")
def update_lab(lab_id: int, payload: LabUpdate, db: Session = Depends(get_db), user=Depends(require_roles("Lab","Doctor"))):
    obj = db.get(LabOrder, lab_id)
    if not obj: raise HTTPException(404, "Lab order not found")
    obj.status = payload.status; obj.result_summary = payload.result_summary; obj.critical = payload.critical
    if payload.critical:
        CRITICAL_LAB_ALERTS.inc()
        db.add(OutboxEvent(event_type="CriticalLabValueDetected", aggregate_id=str(obj.id), payload_json=json.dumps({"lab_order_id":obj.id,"patient_id":obj.patient_id,"requires_clinician_review":True})))
        db.add(Approval(request_type="critical_lab_result", requested_by=user["sub"], summary=f"Critical synthetic lab result for order {obj.id}; clinician review required"))
        db.add(AuditEntry(actor=user["sub"], action="lab.critical_escalated", resource_type="lab_order", resource_id=str(obj.id)))
    db.commit(); db.refresh(obj); return obj

@app.get("/api/pharmacy")
def list_medicines(db: Session = Depends(get_db), user=Depends(require_roles("Pharmacist", "Doctor", "Admin"))):
    return db.scalars(select(Medicine).order_by(Medicine.name)).all()

@app.post("/api/pharmacy", status_code=201)
def create_medicine(payload: MedicineCreate, db: Session = Depends(get_db), user=Depends(require_roles("Pharmacist"))):
    obj = Medicine(**payload.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj

@app.get("/api/beds")
def list_beds(db: Session = Depends(get_db), user=Depends(require_roles("Nurse", "Doctor", "Admin"))):
    return db.scalars(select(Bed).order_by(Bed.ward, Bed.bed_code)).all()

@app.get("/api/invoices")
def list_invoices(db: Session = Depends(get_db), user=Depends(current_user)):
    query = select(Invoice).order_by(Invoice.id.desc())
    if user["role"] == "Patient":
        patient_id = own_patient_id(db, user)
        return db.scalars(query.where(Invoice.patient_id == patient_id)).all() if patient_id else []
    if user["role"] not in ("Admin", "Billing", "SRE"):
        raise HTTPException(403, "Role cannot list invoices")
    return db.scalars(query).all()

@app.post("/api/invoices", status_code=201)
def create_invoice(payload: InvoiceCreate, db: Session = Depends(get_db), user=Depends(require_roles("Billing"))):
    if not db.get(Patient, payload.patient_id):
        raise HTTPException(404, "Patient not found")
    obj = Invoice(**payload.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj

@app.get("/api/prescriptions")
def list_prescriptions(db: Session = Depends(get_db), user=Depends(require_roles("Doctor", "Pharmacist", "Admin"))):
    return db.scalars(select(Prescription).order_by(Prescription.id.desc())).all()

@app.post("/api/prescriptions", status_code=201)
def create_prescription(payload: PrescriptionCreate, db: Session = Depends(get_db), user=Depends(require_roles("Doctor"))):
    if not db.get(Patient, payload.patient_id): raise HTTPException(404, "Patient not found")
    data=payload.model_dump(); data["prescribed_by"]=user["sub"]; item=Prescription(**data, status="PendingReview")
    db.add(item); db.flush()
    db.add(OutboxEvent(event_type="PrescriptionIssued",aggregate_id=str(payload.patient_id),payload_json=json.dumps({"prescription_id":item.id,"patient_id":payload.patient_id})))
    db.add(Approval(request_type="prescription_review", requested_by=user["sub"], summary=f"Review prescription {payload.medicine_name} for patient record {payload.patient_id}"))
    db.add(AuditEntry(actor=user["sub"], action="prescription.created_pending_review", resource_type="prescription"))
    db.commit(); db.refresh(item); return item

@app.post("/api/prescriptions/{prescription_id}/approve")
def approve_prescription(prescription_id:int, db:Session=Depends(get_db), user=Depends(require_roles("Pharmacist","Doctor","Admin"))):
    item=db.get(Prescription,prescription_id)
    if not item: raise HTTPException(404,"Prescription not found")
    if item.status!="PendingReview": raise HTTPException(409,"Prescription is not awaiting review")
    item.status="Approved"; db.add(AuditEntry(actor=user["sub"],action="prescription.approved",resource_type="prescription",resource_id=str(item.id))); db.commit(); db.refresh(item); return item

@app.post("/api/prescriptions/{prescription_id}/dispense")
def dispense_prescription(prescription_id:int, db:Session=Depends(get_db), user=Depends(require_roles("Pharmacist"))):
    item=db.get(Prescription,prescription_id)
    if not item: raise HTTPException(404,"Prescription not found")
    if item.status!="Approved": raise HTTPException(409,"A pharmacist-approved prescription is required before dispensing")
    medicine=db.scalar(select(Medicine).where(Medicine.name.ilike(item.medicine_name)))
    if not medicine: raise HTTPException(409,"Medicine is not present in local inventory")
    if medicine.stock<1: raise HTTPException(409,"Insufficient inventory")
    medicine.stock-=1; item.status="Dispensed"
    PRESCRIPTIONS_DISPENSED.inc()
    db.add(OutboxEvent(event_type="PrescriptionDispensed",aggregate_id=str(item.patient_id),payload_json=json.dumps({"prescription_id":item.id,"patient_id":item.patient_id,"medicine":item.medicine_name})))
    db.add(AuditEntry(actor=user["sub"],action="prescription.dispensed",resource_type="prescription",resource_id=str(item.id))); db.commit(); db.refresh(item); return {"prescription":item,"remaining_stock":medicine.stock}

@app.post("/api/invoices/{invoice_id}/claim-precheck")
def claim_precheck(invoice_id:int, payload:dict, db:Session=Depends(get_db), user=Depends(require_roles("Billing","Admin"))):
    invoice=db.get(Invoice,invoice_id)
    if not invoice: raise HTTPException(404,"Invoice not found")
    supplied=set(payload.get("documents",[])); required={"invoice","discharge_summary","policy_number"}; missing=sorted(required-supplied)
    result={"invoice_id":invoice.id,"complete":not missing,"missing_documents":missing,"status":"ReadyForStaffReview" if not missing else "NeedsInformation"}
    db.add(AuditEntry(actor=user["sub"],action="claim.precheck",resource_type="invoice",resource_id=str(invoice.id))); db.commit(); return result

@app.post("/api/assistant")
def assistant(payload: dict):
    message = str(payload.get("message", "")).strip()
    if not message: raise HTTPException(400, "Message is required")
    return {
        "answer": "I can help explain hospital workflows and navigate appointments, laboratory, pharmacy and billing features. I cannot diagnose, prescribe, or replace a clinician. This is a safe demo response; connect an approved model and governed tools for real agent workflows.",
        "mode": "safe-demo", "requires_human_review": True
    }


@app.get("/api/approvals")
def list_approvals(db: Session = Depends(get_db), user=Depends(require_roles("Doctor", "Nurse", "Pharmacist", "Billing", "Admin"))):
    return db.scalars(select(Approval).order_by(Approval.id.desc())).all()

@app.post("/api/approvals", status_code=201)
def create_approval(payload: ApprovalCreate, db: Session = Depends(get_db)):
    item = Approval(**payload.model_dump())
    db.add(item)
    db.add(AuditEntry(actor=payload.requested_by, action="approval.requested", resource_type=payload.request_type, outcome="success"))
    db.commit(); db.refresh(item)
    return item

@app.post("/api/approvals/{approval_id}/decision")
def decide_approval(approval_id: int, payload: ApprovalDecision, db: Session = Depends(get_db), user=Depends(require_roles("Doctor","Pharmacist","Billing","Admin"))):
    item = db.get(Approval, approval_id)
    if not item: raise HTTPException(404, "Approval not found")
    if item.status != "Pending": raise HTTPException(409, "Approval has already been decided")
    item.status = payload.decision; item.reviewer = payload.reviewer; item.review_note = payload.review_note
    db.add(AuditEntry(actor=payload.reviewer, action="approval." + payload.decision.lower(), resource_type=item.request_type, resource_id=str(item.id)))
    db.commit(); db.refresh(item)
    return item

@app.post("/api/beds/{bed_id}/assign")
def assign_bed(bed_id: int, payload: BedAssignment, db: Session = Depends(get_db), user=Depends(require_roles("Nurse","Admin"))):
    bed = db.get(Bed, bed_id)
    if not bed: raise HTTPException(404, "Bed not found")
    if bed.occupied: raise HTTPException(409, "Bed is already occupied")
    if not db.get(Patient, payload.patient_id): raise HTTPException(404, "Patient not found")
    bed.occupied = True; bed.patient_id = payload.patient_id
    db.add(AuditEntry(actor=payload.actor, action="bed.assigned", resource_type="bed", resource_id=str(bed.id)))
    db.add(OutboxEvent(event_type="PatientAdmitted", aggregate_id=str(payload.patient_id), payload_json=f'{{"patient_id":{payload.patient_id},"bed_id":{bed.id}}}'))
    db.commit(); db.refresh(bed)
    return bed

@app.post("/api/beds/{bed_id}/release")
def release_bed(bed_id: int, actor: str = "nurse-demo", db: Session = Depends(get_db), user=Depends(require_roles("Nurse","Admin"))):
    bed = db.get(Bed, bed_id)
    if not bed: raise HTTPException(404, "Bed not found")
    if not bed.occupied: raise HTTPException(409, "Bed is already available")
    patient_id = bed.patient_id
    bed.occupied = False; bed.patient_id = None
    if patient_id is not None:
        db.add(OutboxEvent(event_type="PatientDischarged",aggregate_id=str(patient_id),payload_json=json.dumps({"patient_id":patient_id,"bed_id":bed.id})))
    db.add(AuditEntry(actor=actor, action="bed.released", resource_type="bed", resource_id=str(bed.id)))
    db.commit(); db.refresh(bed)
    return bed

@app.get("/api/audit")
def list_audit(db: Session = Depends(get_db), user=Depends(require_roles("Admin", "SRE"))):
    return db.scalars(select(AuditEntry).order_by(AuditEntry.id.desc()).limit(200)).all()

@app.get("/api/events/outbox")
def list_outbox(db: Session = Depends(get_db), user=Depends(require_roles("Admin", "SRE"))):
    return db.scalars(select(OutboxEvent).order_by(OutboxEvent.id.desc()).limit(200)).all()

@app.get("/api/notifications")
def notification_status(user=Depends(current_user)):
    return {"provider": "mock", "status": "configured", "message": "No external SMS or email is sent in this training environment."}


from .integrations import TOOLS, task as make_a2a_task
from uuid import uuid4

@app.get("/api/mcp/tools")
def mcp_tool_catalogue(user=Depends(current_user)):
    return {"protocol":"MCP-style local tool registry","tools":TOOLS}

@app.post("/api/mcp/tools/{tool_name}/call")
def call_mcp_tool(tool_name:str,payload:dict,db:Session=Depends(get_db),user=Depends(current_user)):
    if tool_name not in TOOLS: raise HTTPException(404,"Tool not registered")
    allowed=TOOLS[tool_name]["required_role"]
    if user["role"] not in allowed and user["role"]!="Admin": raise HTTPException(403,"Role cannot invoke this tool")
    if tool_name=="search_appointments":
        data=db.scalars(select(Appointment).order_by(Appointment.id.desc()).limit(100)).all()
        return {"content":[{"type":"text","text":json.dumps([{"id":x.id,"doctor":x.doctor_name,"department":x.department,"slot":x.slot,"status":x.status} for x in data])}]}
    if tool_name=="get_hospital_metrics":
        return {"content":[{"type":"json","json":{"patients":db.scalar(select(func.count()).select_from(Patient)) or 0,"appointments":db.scalar(select(func.count()).select_from(Appointment)) or 0,"occupied_beds":db.scalar(select(func.count()).select_from(Bed).where(Bed.occupied.is_(True))) or 0}}]}
    if tool_name=="search_knowledge_base":
        query=str(payload.get("query",""))
        if not query: raise HTTPException(422,"query is required")
        docs=json.load(open(os.path.join(os.path.dirname(__file__),"knowledge_base.json"),encoding="utf-8"))
        return {"content":[{"type":"json","json":x} for x in retrieve_knowledge(query,docs)]}

@app.post("/api/a2a/tasks")
def submit_a2a_task(payload:dict,user=Depends(current_user)):
    source=str(payload.get("source","orchestrator"))
    target=str(payload.get("target",""))
    message=str(payload.get("message","")).strip()
    if target not in [v[0] for v in AGENTS.values()]: raise HTTPException(422,"Unknown target agent")
    if not message: raise HTTPException(422,"message is required")
    return make_a2a_task(str(uuid4()),source,target,message)

@app.get("/api/architecture/services")
def service_catalogue():
    return {"services":[
      {"name":"Identity & Access","responsibility":"Authentication, JWT and role authorisation","runtime":"Independent FastAPI container :8010; HMAC JWT demo issuer"},
      {"name":"Patient","responsibility":"Patient demographics and references","runtime":"Independent FastAPI container with owned SQLite volume; shared API facade also available"},
      {"name":"Doctor & Staff","responsibility":"Clinician and staff directory","runtime":"Independent FastAPI container with owned SQLite volume; generic record API scaffold"},
      {"name":"Appointment","responsibility":"Slot search and booking conflict control","runtime":"Independent FastAPI container with owned SQLite volume; shared API facade also available"},
      {"name":"EMR","responsibility":"Encounter and clinical record lifecycle","runtime":"Independent FastAPI container with owned SQLite volume; generic record API scaffold"},
      {"name":"Lab","responsibility":"Orders, results and critical escalation workflow","runtime":"Independent FastAPI container with owned SQLite volume; shared API facade also available"},
      {"name":"Pharmacy","responsibility":"Inventory and medication safety workflow","runtime":"Independent FastAPI container with owned SQLite volume; shared API facade also available"},
      {"name":"Billing & Insurance","responsibility":"Invoices and claim pre-check","runtime":"Independent FastAPI container with owned SQLite volume; shared API facade also available"},
      {"name":"Bed & Ward","responsibility":"Admission, occupancy and discharge","runtime":"Independent FastAPI container with owned SQLite volume; shared API facade also available"},
      {"name":"Notification","responsibility":"Reminder delivery and retry","runtime":"Independent FastAPI container with durable local outbox; delivery adapter remains mock"},
      {"name":"API Gateway","responsibility":"External routing and policy enforcement","runtime":"Independent FastAPI gateway :8011 proxying core API and service routes; Azure APIM pending"}
    ]}
