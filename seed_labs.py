from app import app
from models import db, PatientLabRecord, Patient, LabTestCatalog, Doctor

def seed_labs():
    with app.app_context():
        # Check if already seeded
        if PatientLabRecord.query.first():
            print("Lab records already exist. Skipping seed.")
            return

        patients = Patient.query.limit(5).all()
        tests = LabTestCatalog.query.limit(5).all()
        doctors = Doctor.query.limit(2).all()

        if not (patients and tests and doctors):
            print("Missing patients, tests, or doctors to seed lab records.")
            return

        seeds = [
            (patients[0].patient_id, tests[0].test_id, doctors[0].doctor_id, 'Negative', 'CBC within normal limits'),
            (patients[1].patient_id, tests[1].test_id, doctors[0].doctor_id, 'Positive', 'Elevated glucose'),
            (patients[2].patient_id, tests[2].test_id, doctors[1].doctor_id, 'Pending',  'Awaiting results'),
        ]

        for pid, tid, did, res, notes in seeds:
            db.session.add(PatientLabRecord(
                patient_id=pid,
                test_id=tid,
                requested_by=did,
                result=res,
                notes=notes
            ))
        
        db.session.commit()
        print("Lab records seeded successfully.")

if __name__ == "__main__":
    seed_labs()
