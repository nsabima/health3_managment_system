from flask import Blueprint, render_template, redirect, url_for, request, flash
from decorators import role_required
from models import db, Department, Doctor, User, Patient

manager_bp = Blueprint('manager', __name__)


@manager_bp.route('/dashboard')
@role_required('Manager')
def dashboard():
    total_doctors  = Doctor.query.count()
    total_depts    = Department.query.count()
    total_patients = Patient.query.count()
    doctors        = Doctor.query.order_by(Doctor.doctor_id.desc()).limit(5).all()
    return render_template('dashboard_manager.html',
        total_doctors=total_doctors,
        total_depts=total_depts,
        total_patients=total_patients,
        doctors=doctors,
    )


# ── Doctors Management ─────────────────────────────────────────────────────────
@manager_bp.route('/doctors')
@role_required('Manager', 'Admin')
def doctors():
    all_doctors = Doctor.query.all()
    return render_template('manager/doctors.html', doctors=all_doctors)


@manager_bp.route('/doctors/add', methods=['GET', 'POST'])
@role_required('Manager', 'Admin')
def add_doctor():
    doctor_users = User.query.filter_by(role='Doctor', status='Active').all()
    # Exclude users who already have a doctor profile
    existing_doctor_user_ids = {d.user_id for d in Doctor.query.all()}
    eligible_users = [u for u in doctor_users if u.user_id not in existing_doctor_user_ids]
    departments    = Department.query.order_by(Department.name).all()

    if request.method == 'POST':
        user_id        = request.form.get('user_id')
        department_id  = request.form.get('department_id') or None
        specialization = request.form.get('specialization', '').strip()
        phone          = request.form.get('phone', '').strip()

        if not user_id:
            flash('Please select a user.', 'danger')
            return redirect(url_for('manager.add_doctor'))

        doctor = Doctor(
            user_id=user_id,
            department_id=department_id,
            specialization=specialization,
            phone=phone,
        )
        db.session.add(doctor)
        db.session.commit()
        flash('Doctor profile created.', 'success')
        return redirect(url_for('manager.doctors'))

    return render_template('manager/doctor_form.html',
        eligible_users=eligible_users,
        departments=departments,
        doctor=None, action='Add')


@manager_bp.route('/doctors/edit/<int:doctor_id>', methods=['GET', 'POST'])
@role_required('Manager', 'Admin')
def edit_doctor(doctor_id):
    doctor      = db.session.get(Doctor, doctor_id)
    departments = Department.query.order_by(Department.name).all()

    if not doctor:
        flash('Doctor not found.', 'danger')
        return redirect(url_for('manager.doctors'))

    if request.method == 'POST':
        doctor.department_id  = request.form.get('department_id') or None
        doctor.specialization = request.form.get('specialization', '').strip()
        doctor.phone          = request.form.get('phone', '').strip()
        db.session.commit()
        flash('Doctor profile updated.', 'success')
        return redirect(url_for('manager.doctors'))

    return render_template('manager/doctor_form.html',
        doctor=doctor,
        departments=departments,
        eligible_users=[doctor.user],
        action='Edit')


@manager_bp.route('/doctors/delete/<int:doctor_id>', methods=['POST'])
@role_required('Manager', 'Admin')
def delete_doctor(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if doctor:
        db.session.delete(doctor)
        db.session.commit()
        flash('Doctor profile removed.', 'success')
    return redirect(url_for('manager.doctors'))
