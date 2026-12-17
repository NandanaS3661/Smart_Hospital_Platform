from sqlalchemy import select
from .db import Base, engine, SessionLocal
from .models import Patient, Medicine, Bed, Invoice

Base.metadata.create_all(bind=engine)
db = SessionLocal()
try:
    if not db.scalar(select(Patient).limit(1)):
        patients = [
            Patient(patient_ref="PT-10001", full_name="Aarav Nair", age=34, phone="9000000001"),
            Patient(patient_ref="PT-10002", full_name="Meera Das", age=46, phone="9000000002"),
            Patient(patient_ref="PT-10003", full_name="Ishaan Menon", age=21, phone="9000000003"),
        ]
        db.add_all(patients); db.flush()
        db.add_all([
            Medicine(name="Paracetamol 500mg", stock=120, reorder_level=30),
            Medicine(name="Amoxicillin 250mg", stock=8, reorder_level=20),
            Medicine(name="Cetirizine 10mg", stock=42, reorder_level=15),
        ])
        db.add_all([
            Bed(ward="General", bed_code="GEN-01", occupied=True),
            Bed(ward="General", bed_code="GEN-02", occupied=False),
            Bed(ward="ICU", bed_code="ICU-01", occupied=True),
            Bed(ward="Pediatrics", bed_code="PED-01", occupied=False),
        ])
        db.add(Invoice(patient_id=patients[0].id, amount=2450.00, status="Pending"))
        db.commit()
        print("Synthetic demo records created.")
    else:
        print("Seed data already exists.")
finally:
    db.close()
