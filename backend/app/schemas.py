from pydantic import BaseModel, Field

class PatientCreate(BaseModel):
    patient_ref: str = Field(min_length=3, max_length=24)
    full_name: str = Field(min_length=2, max_length=120)
    age: int = Field(ge=0, le=120)
    phone: str = ""

class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_name: str
    department: str
    slot: str

class LabCreate(BaseModel):
    patient_id: int
    test_name: str

class LabUpdate(BaseModel):
    status: str
    result_summary: str = "Result recorded"
    critical: bool = False

class MedicineCreate(BaseModel):
    name: str
    stock: int = Field(ge=0)
    reorder_level: int = Field(default=10, ge=0)

class InvoiceCreate(BaseModel):
    patient_id: int
    amount: float = Field(gt=0)

class ApprovalCreate(BaseModel):
    request_type: str = Field(min_length=2, max_length=60)
    requested_by: str = Field(min_length=2, max_length=120)
    summary: str = Field(min_length=3, max_length=500)

class ApprovalDecision(BaseModel):
    reviewer: str = Field(min_length=2, max_length=120)
    decision: str = Field(pattern="^(Approved|Rejected)$")
    review_note: str = Field(default="", max_length=500)

class BedAssignment(BaseModel):
    patient_id: int
    actor: str = Field(default="nurse-demo", max_length=120)

class AuditCreate(BaseModel):
    actor: str = Field(min_length=2, max_length=120)
    action: str = Field(min_length=2, max_length=80)
    resource_type: str = Field(min_length=2, max_length=80)
    resource_id: str = ""
    outcome: str = "success"


class PrescriptionCreate(BaseModel):
    patient_id: int
    medicine_name: str = Field(min_length=2, max_length=120)
    instructions: str = Field(default="", max_length=500)
    prescribed_by: str = Field(min_length=2, max_length=120)
