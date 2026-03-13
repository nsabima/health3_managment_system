from app import create_app, db
from models import User, Department, Doctor, LabTestCatalog, Patient, PatientLabRecord
from werkzeug.security import generate_password_hash
from datetime import date

app = create_app()

def setup():
    with app.app_context():
        print("Creating tables...")
        db.create_all()
        
        print("Seeding data...")
        # ── Users ─────────────────────────────────────────────────────
        users = [
            User(username='admin',       password=generate_password_hash('admin123'),   role='Admin'),
            User(username='manager',     password=generate_password_hash('manager123'), role='Manager'),
            User(username='dr_smith',    password=generate_password_hash('doctor123'),  role='Doctor'),
            User(username='lab_jones',   password=generate_password_hash('lab123'),     role='Lab_Manager'),
            User(username='dr_patel',    password=generate_password_hash('doctor123'),  role='Doctor'),
        ]
        db.session.add_all(users)
        db.session.commit()

        # ── Departments ───────────────────────────────────────────────
        depts = [
            Department(name='Cardiology',       description='Heart and cardiovascular system'),
            Department(name='Neurology',        description='Brain and nervous system'),
            Department(name='Orthopedics',      description='Bones, joints and muscles'),
            Department(name='Pathology / Lab',  description='Laboratory diagnostics'),
        ]
        db.session.add_all(depts)
        db.session.commit()

        # ── Doctors ───────────────────────────────────────────────
        doctors = [
            Doctor(user_id=users[2].user_id, department_id=depts[0].department_id, specialization='Cardiologist',     phone='+1-555-0101'),
            Doctor(user_id=users[4].user_id, department_id=depts[1].department_id, specialization='Neurologist',      phone='+1-555-0102'),
        ]
        db.session.add_all(doctors)
        db.session.commit()

        # Update Head Doctor
        depts[0].head_doctor_id = doctors[0].doctor_id
        db.session.commit()

        # ── Lab Test Catalog ──────────────────────────────────────────
        tests = [
            LabTestCatalog(test_name='Complete Blood Count (CBC)',  description='Full blood panel',            normal_range='Various'),
            LabTestCatalog(test_name='Blood Glucose',               description='Fasting glucose level',       normal_range='70-100 mg/dL'),
            LabTestCatalog(test_name='Lipid Panel',                 description='Cholesterol and triglycerides',normal_range='< 200 mg/dL'),
            LabTestCatalog(test_name='COVID-19 PCR',                description='SARS-CoV-2 nucleic acid test',normal_range='Negative'),
        ]
        db.session.add_all(tests)
        db.session.commit()

        # ── Patients ──────────────────────────────────────────────────
        patients = [
            Patient(full_name='Alice Johnson',   date_of_birth=date(1985, 3, 14), gender='Female', phone='+1-555-1001', assigned_doctor_id=doctors[0].doctor_id),
            Patient(full_name='Bob Martinez',    date_of_birth=date(1972, 7, 22), gender='Male',   phone='+1-555-1002', assigned_doctor_id=doctors[0].doctor_id),
        ]
        db.session.add_all(patients)
        db.session.commit()

        print("Database setup complete!")

if __name__ == "__main__":
    setup()
