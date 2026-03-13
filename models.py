from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

# ── Users ──────────────────────────────────────────────────────────────────────
class User(db.Model, UserMixin):
    __tablename__ = 'users'

    user_id    = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username   = db.Column(db.String(100), nullable=False, unique=True)
    password   = db.Column(db.String(255), nullable=False)
    role       = db.Column(db.Enum('Admin', 'Manager', 'Doctor', 'Lab_Manager'), nullable=False)
    status     = db.Column(db.Enum('Active', 'Inactive'), default='Active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to Doctor profile
    doctor_profile = db.relationship('Doctor', back_populates='user', uselist=False, cascade='all, delete-orphan', passive_deletes=True)

    def get_id(self):
        return str(self.user_id)

    def is_active(self):
        return self.status == 'Active'

    def __repr__(self):
        return f'<User {self.username} [{self.role}]>'


# ── Departments ────────────────────────────────────────────────────────────────
class Department(db.Model):
    __tablename__ = 'departments'

    department_id  = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name           = db.Column(db.String(150), nullable=False, unique=True)
    description    = db.Column(db.Text)
    head_doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.doctor_id', ondelete='SET NULL', use_alter=True, name='fk_dept_head'), nullable=True)
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    doctors  = db.relationship('Doctor', foreign_keys='Doctor.department_id', back_populates='department')
    head     = db.relationship('Doctor', foreign_keys=[head_doctor_id], uselist=False)

    def __repr__(self):
        return f'<Department {self.name}>'


# ── Doctors ───────────────────────────────────────────────────────────────────
class Doctor(db.Model):
    __tablename__ = 'doctors'

    doctor_id      = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id        = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    department_id  = db.Column(db.Integer, db.ForeignKey('departments.department_id', ondelete='SET NULL'), nullable=True)
    specialization = db.Column(db.String(150))
    phone          = db.Column(db.String(20))

    # Relationships
    user       = db.relationship('User', back_populates='doctor_profile')
    department = db.relationship('Department', foreign_keys=[department_id], back_populates='doctors')
    patients   = db.relationship('Patient', back_populates='assigned_doctor')
    lab_records_requested = db.relationship('PatientLabRecord', back_populates='requesting_doctor')

    @property
    def full_name(self):
        return f"Dr. {self.user.username}" if self.user else "Unknown"

    def __repr__(self):
        return f'<Doctor {self.doctor_id}>'


# ── Patients ──────────────────────────────────────────────────────────────────
class Patient(db.Model):
    __tablename__ = 'patients'

    patient_id         = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name          = db.Column(db.String(200), nullable=False)
    date_of_birth      = db.Column(db.Date)
    gender             = db.Column(db.Enum('Male', 'Female', 'Other'), default='Other')
    phone              = db.Column(db.String(20))
    address            = db.Column(db.Text)
    assigned_doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.doctor_id', ondelete='SET NULL'), nullable=True)
    created_at         = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    assigned_doctor = db.relationship('Doctor', back_populates='patients')
    lab_records     = db.relationship('PatientLabRecord', back_populates='patient', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Patient {self.full_name}>'


# ── Lab Test Catalog ──────────────────────────────────────────────────────────
class LabTestCatalog(db.Model):
    __tablename__ = 'lab_test_catalog'

    test_id      = db.Column(db.Integer, primary_key=True, autoincrement=True)
    test_name    = db.Column(db.String(200), nullable=False, unique=True)
    description  = db.Column(db.Text)
    normal_range = db.Column(db.String(100))

    records = db.relationship('PatientLabRecord', back_populates='test')

    def __repr__(self):
        return f'<LabTest {self.test_name}>'


# ── Patient Lab Records ───────────────────────────────────────────────────────
class PatientLabRecord(db.Model):
    __tablename__ = 'patient_lab_records'

    record_id    = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id   = db.Column(db.Integer, db.ForeignKey('patients.patient_id', ondelete='CASCADE'), nullable=False)
    test_id      = db.Column(db.Integer, db.ForeignKey('lab_test_catalog.test_id', ondelete='CASCADE'), nullable=False)
    requested_by = db.Column(db.Integer, db.ForeignKey('doctors.doctor_id', ondelete='CASCADE'), nullable=False)
    result       = db.Column(db.Enum('Positive', 'Negative', 'Pending'), default='Pending')
    notes        = db.Column(db.Text)
    requested_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    patient           = db.relationship('Patient', back_populates='lab_records')
    test              = db.relationship('LabTestCatalog', back_populates='records')
    requesting_doctor = db.relationship('Doctor', back_populates='lab_records_requested')

    def __repr__(self):
        return f'<LabRecord {self.record_id} [{self.result}]>'
