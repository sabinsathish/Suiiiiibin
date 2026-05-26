from sqlalchemy import inspect, text
from database import SessionLocal, Admin, AshaWorker, Patient, engine
from auth import hash_password
from config import ADMIN_PHONE, ADMIN_PASSWORD

SAMPLE_ASHA = [
    {"name": "Lakshmi", "phone": "9876500001", "sip_extension": "2001", "village": "Kolar", "is_available": True},
    {"name": "Meena", "phone": "9876500002", "sip_extension": "2002", "village": "Hoskote", "is_available": True},
    {"name": "Kavya", "phone": "9876500003", "sip_extension": "2003", "village": "Malur", "is_available": True},
    {"name": "Asha Devi", "phone": "9876500004", "sip_extension": "2004", "village": "Mulbagal", "is_available": True},
]

SAMPLE_PATIENTS = [
    {"name": "Ramesh", "phone": "9876543210", "sip_extension": "1001", "village": "Kolar"},
    {"name": "Savitri", "phone": "9876543211", "sip_extension": "1002", "village": "Hoskote"},
    {"name": "Govind", "phone": "9876543212", "sip_extension": "1003", "village": "Malur"},
    {"name": "Lakshmi Devi", "phone": "9876543213", "sip_extension": "1004", "village": "Mulbagal"},
]

SIP_UPDATES = [
    ("Lakshmi", "2001"),
    ("Meena", "2002"),
    ("Kavya", "2003"),
    ("Asha Devi", "2004"),
]


def _migrate_columns():
    """Add columns to existing SQLite DBs."""
    insp = inspect(engine)
    with engine.connect() as conn:
        if "asha_workers" in insp.get_table_names():
            cols = [c["name"] for c in insp.get_columns("asha_workers")]
            if "sip_extension" not in cols:
                conn.execute(text("ALTER TABLE asha_workers ADD COLUMN sip_extension VARCHAR(10)"))
                conn.commit()
        if "patients" in insp.get_table_names():
            cols = [c["name"] for c in insp.get_columns("patients")]
            if "sip_extension" not in cols:
                conn.execute(text("ALTER TABLE patients ADD COLUMN sip_extension VARCHAR(10)"))
                conn.commit()
        if "call_logs" in insp.get_table_names():
            cols = [c["name"] for c in insp.get_columns("call_logs")]
            if "language" not in cols:
                conn.execute(text("ALTER TABLE call_logs ADD COLUMN language VARCHAR(20)"))
                conn.commit()


def seed_database():
    _migrate_columns()
    db = SessionLocal()
    try:
        if not db.query(Admin).filter(Admin.phone == ADMIN_PHONE).first():
            admin = Admin(
                phone=ADMIN_PHONE,
                password_hash=hash_password(ADMIN_PASSWORD),
                name="Health Seva Admin",
            )
            db.add(admin)

        if db.query(AshaWorker).count() == 0:
            for w in SAMPLE_ASHA:
                db.add(AshaWorker(**w))
        else:
            for name, ext in SIP_UPDATES:
                worker = db.query(AshaWorker).filter(AshaWorker.name == name).first()
                if worker and not worker.sip_extension:
                    worker.sip_extension = ext

        if db.query(Patient).count() == 0:
            for p in SAMPLE_PATIENTS:
                db.add(Patient(**p))
        else:
            for p in SAMPLE_PATIENTS:
                patient = db.query(Patient).filter(Patient.name == p["name"]).first()
                if patient and not patient.sip_extension:
                    patient.sip_extension = p["sip_extension"]

        db.commit()
        print("Database seeded successfully.")
    finally:
        db.close()
