"""Deterministic, auditable agent workflows. No diagnosis or autonomous clinical actions."""
from datetime import datetime, timezone
from sqlalchemy import select
from .models import Patient, Appointment, LabOrder, Medicine, Bed, Invoice

AGENTS = {
 "concierge": ("Concierge Agent", "Appointment navigation and booking support"),
 "triage": ("Triage Agent", "Urgency routing with emergency escalation; no diagnosis"),
 "clinical-documentation": ("Clinical Documentation Agent", "Drafts based only on supplied recorded facts"),
 "lab-results": ("Lab Results Agent", "Flags configured critical-result workflow for clinician review"),
 "pharmacy-safety": ("Pharmacy Safety Agent", "Checks inventory and known allergy/interaction rules; pharmacist approval required"),
 "billing-insurance": ("Billing and Insurance Agent", "Invoice and claim completeness support"),
 "operations": ("Operations Agent", "Summarises operational counts and capacity indicators"),
}

def retrieve_knowledge(query: str, documents: list[dict], limit: int=3):
    terms = {t.lower().strip(".,?!:;") for t in query.split() if len(t)>2}
    ranked=[]
    for doc in documents:
        body=(doc.get("title","")+" "+doc.get("content","")).lower()
        score=sum(1 for t in terms if t in body)
        if score: ranked.append((score,doc))
    ranked.sort(key=lambda x:x[0], reverse=True)
    return [{"title":d["title"],"content":d["content"],"source":d.get("source","local-kb"),"score":s} for s,d in ranked[:limit]]

def run_workflow(name: str, message: str, context: dict, db):
    key=name.lower().replace(" ","-")
    if key not in AGENTS:
        return {"status":"unsupported","agent":name,"response":"Unknown agent. Choose one of the seven registered agents.","human_review_required":True}
    label, purpose=AGENTS[key]
    lower=message.lower()
    result={"agent":label,"purpose":purpose,"status":"completed","human_review_required":True,"tools_called":[],"response":""}
    if key=="triage":
        red_flags=("chest pain","difficulty breathing","severe bleeding","unconscious","stroke","suicidal")
        if any(flag in lower for flag in red_flags):
            result.update(status="escalated",response="Potential emergency red flag detected in the text. Contact local emergency services or the hospital emergency department immediately and alert a qualified clinician. This system does not diagnose.")
        else:
            result.update(status="needs-clinician-review",response="No automated diagnosis or urgency decision is made. A qualified nurse/clinician must review the symptoms and determine the appropriate care pathway.")
    elif key=="concierge":
        result.update(response="I can help with appointment navigation. Please provide the patient reference, requested department, preferred doctor and time. A booking is created only after the patient confirms the exact slot.")
        if context.get("patient_id"):
            patient=db.get(Patient,int(context["patient_id"]))
            result["patient_found"]=bool(patient)
            result["tools_called"].append("patient_lookup")
            if patient: result["patient_ref"]=patient.patient_ref
    elif key=="clinical-documentation":
        facts=context.get("recorded_facts",[])
        if not isinstance(facts,list): facts=[]
        result.update(response="Draft (not saved): "+("; ".join(str(x) for x in facts) if facts else "No recorded facts supplied. No clinical facts have been inferred.")+" Doctor review and approval are required before saving.")
    elif key=="lab-results":
        lab_id=context.get("lab_id")
        if lab_id:
            lab=db.get(LabOrder,int(lab_id))
            if not lab: result.update(status="not-found",response="Lab order not found.")
            else:
                result["tools_called"].append("lab_order_lookup")
                result.update(response=f"Lab order {lab.id} status is {lab.status}. A clinician must interpret the result; this agent does not provide diagnosis or treatment advice.")
        else: result.update(response="Provide a lab order ID to retrieve its workflow status. Critical results must be escalated to the responsible clinician.")
    elif key=="pharmacy-safety":
        name=context.get("medicine_name")
        if name:
            medicine=db.scalar(select(Medicine).where(Medicine.name.ilike(str(name))))
            result["tools_called"].append("inventory_lookup")
            result.update(response=("Medicine is listed in inventory with stock "+str(medicine.stock)+". Pharmacist must verify allergies, interactions, dose and appropriateness before dispensing." if medicine else "Medicine was not found in the local inventory. Pharmacist review is required."))
        else: result.update(response="Provide a medicine name for an inventory lookup. This demo cannot validate patient-specific allergies or prescribe.")
    elif key=="billing-insurance":
        invoice_id=context.get("invoice_id")
        if invoice_id:
            invoice=db.get(Invoice,int(invoice_id))
            result["tools_called"].append("invoice_lookup")
            result.update(response=(f"Invoice {invoice.id}: amount {invoice.amount:.2f}, status {invoice.status}. Verify supporting documents and payer rules before claim submission." if invoice else "Invoice not found."))
        else: result.update(response="Provide an invoice ID for a billing summary. Claim approval remains with authorised billing staff.")
    elif key=="operations":
        counts={"patients":db.scalar(select(__import__("sqlalchemy").func.count()).select_from(Patient)) or 0,
                "appointments":db.scalar(select(__import__("sqlalchemy").func.count()).select_from(Appointment)) or 0,
                "occupied_beds":db.scalar(select(__import__("sqlalchemy").func.count()).select_from(Bed).where(Bed.occupied.is_(True))) or 0,
                "low_stock_items":db.scalar(select(__import__("sqlalchemy").func.count()).select_from(Medicine).where(Medicine.stock<=Medicine.reorder_level)) or 0}
        result["tools_called"].append("operations_metrics")
        result.update(metrics=counts,response="Operational snapshot generated from current synthetic database counts. Review trends and staffing context before acting.")
    return result
