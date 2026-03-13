from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import current_user
from decorators import role_required
from models import db, Doctor, Patient, LabTestCatalog, PatientLabRecord

doctor_bp = Blueprint('doctor', __name__)


def _get_current_doctor():
    """Return the Doctor profile for the logged-in doctor user."""
    return Doctor.query.filter_by(user_id=current_user.user_id).first()


@doctor_bp.route('/dashboard')
@role_required('Doctor')
def dashboard():
    doctor = _get_current_doctor()
    if not doctor:
        flash('No doctor profile found for your account. Contact an administrator.', 'warning')
        return redirect(url_for('auth.logout'))

    my_patients  = Patient.query.filter_by(assigned_doctor_id=doctor.doctor_id).count()
    pending_labs = PatientLabRecord.query.filter_by(requested_by=doctor.doctor_id, result='Pending').count()
    recent_labs  = (PatientLabRecord.query
                    .filter_by(requested_by=doctor.doctor_id)
                    .order_by(PatientLabRecord.requested_at.desc())
                    .limit(5).all())
    return render_template('dashboard_doctor.html',
        doctor=doctor,
        my_patients=my_patients,
        pending_labs=pending_labs,
        recent_labs=recent_labs,
    )


# ── Patients ──────────────────────────────────────────────────────────────────
@doctor_bp.route('/patients')
@role_required('Doctor')
def patients():
    doctor   = _get_current_doctor()
    patients = Patient.query.filter_by(assigned_doctor_id=doctor.doctor_id).order_by(Patient.created_at.desc()).all() if doctor else []
    return render_template('doctor/patients.html', patients=patients, doctor=doctor)


@doctor_bp.route('/patients/add', methods=['GET', 'POST'])
@role_required('Doctor')
def add_patient():
    doctor = _get_current_doctor()
    if request.method == 'POST':
        full_name  = request.form.get('full_name', '').strip()
        dob        = request.form.get('date_of_birth') or None
        gender     = request.form.get('gender', 'Other')
        phone      = request.form.get('phone', '').strip()
        address    = request.form.get('address', '').strip()

        if not full_name:
            flash('Patient name is required.', 'danger')
            return redirect(url_for('doctor.add_patient'))

        patient = Patient(
            full_name=full_name,
            date_of_birth=dob,
            gender=gender,
            phone=phone,
            address=address,
            assigned_doctor_id=doctor.doctor_id if doctor else None,
        )
        db.session.add(patient)
        db.session.commit()
        flash(f'Patient "{full_name}" registered successfully.', 'success')
        return redirect(url_for('doctor.patients'))

    return render_template('doctor/patient_form.html', doctor=doctor, patient=None)


@doctor_bp.route('/patients/view/<int:patient_id>')
@role_required('Doctor')
def view_patient(patient_id):
    doctor  = _get_current_doctor()
    patient = db.session.get(Patient, patient_id)
    if not patient:
        flash('Patient not found.', 'danger')
        return redirect(url_for('doctor.patients'))
    lab_records = patient.lab_records
    return render_template('doctor/patient_view.html', patient=patient, lab_records=lab_records, doctor=doctor)


# ── Lab Requests ──────────────────────────────────────────────────────────────
@doctor_bp.route('/lab-requests')
@role_required('Doctor')
def lab_requests():
    doctor = _get_current_doctor()
    records = (PatientLabRecord.query
               .filter_by(requested_by=doctor.doctor_id)
               .order_by(PatientLabRecord.requested_at.desc()).all()) if doctor else []
    return render_template('doctor/lab_requests.html', records=records, doctor=doctor)


@doctor_bp.route('/lab-requests/add', methods=['GET', 'POST'])
@role_required('Doctor')
def add_lab_request():
    doctor   = _get_current_doctor()
    patients = Patient.query.filter_by(assigned_doctor_id=doctor.doctor_id).all() if doctor else []
    tests    = LabTestCatalog.query.order_by(LabTestCatalog.test_name).all()

    if request.method == 'POST':
        patient_id = request.form.get('patient_id')
        test_id    = request.form.get('test_id')
        notes      = request.form.get('notes', '').strip()

        if not patient_id or not test_id:
            flash('Patient and test are required.', 'danger')
            return redirect(url_for('doctor.add_lab_request'))

        record = PatientLabRecord(
            patient_id=patient_id,
            test_id=test_id,
            requested_by=doctor.doctor_id,
            result='Pending',
            notes=notes,
        )
        db.session.add(record)
        db.session.commit()
        flash('Lab test requested successfully.', 'success')
        return redirect(url_for('doctor.lab_requests'))

    return render_template('doctor/lab_request_form.html',
        patients=patients, tests=tests, doctor=doctor)


@doctor_bp.route('/lab-requests/cancel/<int:record_id>', methods=['POST'])
@role_required('Doctor')
def cancel_lab_request(record_id):
    doctor = _get_current_doctor()
    record = db.session.get(PatientLabRecord, record_id)
    
    if not record:
        flash('Lab request not found.', 'danger')
        return redirect(url_for('doctor.lab_requests'))
    
    if record.requested_by != doctor.doctor_id:
        flash('You are not authorized to cancel this request.', 'danger')
        return redirect(url_for('doctor.lab_requests'))
    
    if record.result != 'Pending':
        flash('Only pending requests can be cancelled.', 'warning')
        return redirect(url_for('doctor.lab_requests'))

    try:
        db.session.delete(record)
        db.session.commit()
        flash('Lab request cancelled successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error cancelling request: {str(e)}', 'danger')

    return redirect(url_for('doctor.lab_requests'))
